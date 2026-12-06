"""QLoRA fine-tuning of Llama-3.1-8B-Instruct with Unsloth - written for a free Kaggle T4 GPU.

PURPOSE: teach the student model the teacher's output format and judgement in one epoch.
Run in a Kaggle notebook with GPU T4 + Internet on, after uploading train/val/test.jsonl as a Kaggle Dataset.
    !pip install -q unsloth
"""
import math
import time

from datasets import load_dataset
from trl import SFTConfig, SFTTrainer
from unsloth import FastLanguageModel
from unsloth.chat_templates import get_chat_template, train_on_responses_only

DATA = "/kaggle/input/skills-dataset"
BASE_MODEL = "unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit"
MAX_LEN, MAX_STEPS = 4096, 30          # 30 = timing run first; then -1 = one full epoch
BATCH, GRAD_ACC, LR, LORA_R, SEED = 1, 8, 2e-4, 16, 42

# 1) base model in 4-bit + LoRA adapters on all attention and MLP projections
model, tokenizer = FastLanguageModel.from_pretrained(BASE_MODEL, max_seq_length=MAX_LEN, load_in_4bit=True)
model = FastLanguageModel.get_peft_model(
    model, r=LORA_R, lora_alpha=LORA_R, lora_dropout=0, bias="none",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    use_gradient_checkpointing="unsloth", random_state=SEED)

# 2) chat JSONL -> Llama-3.1 chat text; drop examples that would be cut
tokenizer = get_chat_template(tokenizer, chat_template="llama-3.1")
data = load_dataset("json", data_files={"train": f"{DATA}/train.jsonl", "val": f"{DATA}/val.jsonl"})
data = data.map(lambda ex: {"text": tokenizer.apply_chat_template(ex["messages"], tokenize=False)})
data = data.filter(lambda ex: len(tokenizer(ex["text"]).input_ids) <= MAX_LEN)

# 3) trainer: the loss is computed on the assistant answer only, not on the long posting
trainer = SFTTrainer(
    model=model, tokenizer=tokenizer, train_dataset=data["train"],
    args=SFTConfig(dataset_text_field="text", max_seq_length=MAX_LEN,
                   per_device_train_batch_size=BATCH, gradient_accumulation_steps=GRAD_ACC,
                   num_train_epochs=1, max_steps=MAX_STEPS, learning_rate=LR, warmup_steps=20,
                   lr_scheduler_type="linear", optim="adamw_8bit", weight_decay=0.01, fp16=True,
                   logging_steps=5, save_steps=100, save_total_limit=2,
                   output_dir="/kaggle/working/checkpoints", report_to="none", seed=SEED))
trainer = train_on_responses_only(trainer,
                                  instruction_part="<|start_header_id|>user<|end_header_id|>\n\n",
                                  response_part="<|start_header_id|>assistant<|end_header_id|>\n\n")

# 4) train (after a Kaggle time-out: trainer.train(resume_from_checkpoint=True)) and estimate a full epoch
t0 = time.time()
res = trainer.train()
minutes = (time.time() - t0) / 60
steps_full = math.ceil(len(data["train"]) / (BATCH * GRAD_ACC))
print(f"{res.global_step} steps in {minutes:.1f} min -> full epoch ≈ {steps_full * minutes / res.global_step / 60:.1f} h")

# 5) save the LoRA adapter (small); merge + GGUF export happens in a second notebook:
#    model.save_pretrained_gguf("gguf", tokenizer, quantization_method="q4_k_m")  -> deploy/Modelfile
model.save_pretrained("/kaggle/working/adapter")
tokenizer.save_pretrained("/kaggle/working/adapter")
