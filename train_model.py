from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer, DataCollatorForLanguageModeling
import torch

model_name = "Qwen/Qwen2.5-0.5B-Instruct"
print(f"⏳ [1] جاري تحميل النموذج الأساسي: {model_name}...")
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.float32)

print("📚 [2] جاري تحميل بيانات التدريب...")
dataset = load_dataset('json', data_files='train_data.json', split='train')

def format_data(example):
    text = f"<|im_start|>user\n{example['instruction']}<|im_end|>\n<|im_start|>assistant\n{example['output']}<|im_end|>"
    return tokenizer(text, truncation=True, padding="max_length", max_length=256)

dataset = dataset.map(format_data, remove_columns=["instruction", "output"])

print("⚙️ [3] جاري إعداد عملية التدريب...")
training_args = TrainingArguments(
    output_dir="./my_trained_agent",
    num_train_epochs=10,
    per_device_train_batch_size=1,
    save_steps=10,
    logging_steps=1,
    learning_rate=2e-5,
    remove_unused_columns=False,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset,
    data_collator=DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False),
)

print("🚀 [4] بدء تدريب نموذجك الخاص...")
trainer.train()

trainer.save_model("./my_trained_agent")
tokenizer.save_pretrained("./my_trained_agent")
print("✅ [5] تم تدريب النموذج وحفظه في المجلد ./my_trained_agent")
