import os,sys,json,subprocess
from pathlib import Path
os.environ['TOKENIZERS_PARALLELISM']='false'
os.environ['HF_HUB_DISABLE_XET']='1'
print('LASTSIGNAL BOOT',flush=True)
subprocess.check_call([sys.executable,'-m','pip','install','--quiet','--no-cache-dir','transformers==4.55.4','peft==0.17.1'])
print('LASTSIGNAL LIBS INSTALLED',flush=True)
import torch
from torch.utils.data import Dataset
from transformers import AutoTokenizer,AutoModelForCausalLM,TrainingArguments,Trainer
from peft import LoraConfig,get_peft_model
MODEL='Qwen/Qwen3-0.6B'
TRAIN='/opt/ml/input/data/train/train.jsonl'
EVAL='/opt/ml/input/data/eval/eval.jsonl'
SAVE=Path(os.getenv('SM_MODEL_DIR','/opt/ml/model'));SAVE.mkdir(parents=True,exist_ok=True)
assert torch.cuda.is_available(),'CUDA device missing'
print('LASTSIGNAL GPU',torch.cuda.get_device_name(0),flush=True)
load=lambda name:[json.loads(line) for line in open(name,encoding='utf-8') if line.strip()]
rows=load(TRAIN);tests=load(EVAL)[:3]
tok=AutoTokenizer.from_pretrained(MODEL,trust_remote_code=False)
if tok.pad_token_id is None:tok.pad_token=tok.eos_token
model=AutoModelForCausalLM.from_pretrained(MODEL,torch_dtype=torch.float16,trust_remote_code=False).to('cuda')
model.config.use_cache=False
SYSTEM='You are LastSignal, an experimental offline assistant. Answer in Vietnamese, make practical plans using information given by the user, and state uncertainty. Never invent current data or guarantee survival. For dangerous situations avoid unverified claims.'
def prompt(question):
    messages=[{'role':'system','content':SYSTEM},{'role':'user','content':question}]
    try:return tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
    except TypeError:return tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
def generate(m,q):
    inp=tok(prompt(q),return_tensors='pt',add_special_tokens=False).to('cuda')
    m.eval()
    with torch.no_grad():out=m.generate(**inp,max_new_tokens=55,do_sample=False,pad_token_id=tok.eos_token_id,use_cache=True)
    return tok.decode(out[0][inp['input_ids'].shape[1]:],skip_special_tokens=True).strip()
print('LASTSIGNAL BASELINE START',flush=True)
before=[{'q':x['question'],'answer':generate(model,x['question'])} for x in tests]
print('LASTSIGNAL BASELINE DONE',flush=True)
model=get_peft_model(model,LoraConfig(r=8,lora_alpha=16,lora_dropout=0.05,bias='none',task_type='CAUSAL_LM',target_modules=['q_proj','k_proj','v_proj','o_proj']))
model.config.use_cache=False
class DS(Dataset):
    def __init__(self,items):
        self.data=[]
        for x in items:
            p=tok(prompt(x['question']),add_special_tokens=False)['input_ids']
            a=tok(x['answer']+tok.eos_token,add_special_tokens=False)['input_ids'][:max(0,384-len(p))]
            if not a:continue
            self.data.append({'input_ids':p+a,'labels':[-100]*len(p)+a,'attention_mask':[1]*(len(p)+len(a))})
    def __len__(self):return len(self.data)
    def __getitem__(self,i):return self.data[i]
def collate(batch):
    n=((max(len(x['input_ids']) for x in batch)+7)//8)*8
    return {k:torch.tensor([x[k]+[(-100 if k=='labels' else (tok.pad_token_id if k=='input_ids' else 0))]*(n-len(x[k])) for x in batch],dtype=torch.long) for k in ['input_ids','labels','attention_mask']}
args=TrainingArguments(output_dir='/tmp/lastsignal',max_steps=14,per_device_train_batch_size=1,gradient_accumulation_steps=4,fp16=True,learning_rate=0.0002,warmup_steps=2,logging_steps=2,save_strategy='no',report_to='none',remove_unused_columns=False,optim='adamw_torch',dataloader_num_workers=0)
trainer=Trainer(model=model,args=args,train_dataset=DS(rows),data_collator=collate)
print('LASTSIGNAL TRAIN START',flush=True)
r=trainer.train()
print('LASTSIGNAL TRAIN DONE',r.metrics,flush=True)
model.config.use_cache=True
after=[{'q':x['question'],'answer':generate(model,x['question'])} for x in tests]
model.save_pretrained(str(SAVE));tok.save_pretrained(str(SAVE))
(SAVE/'pilot_eval.json').write_text(json.dumps({'before':before,'after':after,'metrics':r.metrics,'train_count':len(rows),'disclaimer':'Experimental demo only, not validated survival guidance.'},ensure_ascii=False,indent=2),encoding='utf-8')
print('LASTSIGNAL SAVED',flush=True)
