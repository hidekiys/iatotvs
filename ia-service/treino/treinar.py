"""
Fine-tuning do BERTimbau para classificação de padrões em reuniões.

Entrada esperada: data/rotulados/dados_rotulados.csv
Colunas: texto, label
Labels: NEUTRO | GATILHO_COMPRA | INSATISFACAO | OPORTUNIDADE

Execução:
    python treino/treinar.py
"""

import os
import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    get_linear_schedule_with_warmup,
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

DADOS_PATH = "data/rotulados/dados_rotulados.csv"
MODEL_OUT   = "models/bertimbau_finetuned"
BASE_MODEL  = "neuralmind/bert-base-portuguese-cased"

LABELS     = ["NEUTRO", "GATILHO_COMPRA", "INSATISFACAO", "OPORTUNIDADE"]
EPOCHS     = 4
BATCH_SIZE = 16
MAX_LEN    = 128   # 128 em vez de 256 — 2x mais rápido na CPU sem perda significativa
LR         = 2e-5

DEVICE = torch.device("cpu")
print(f"Dispositivo: CPU (AMD GPU não tem suporte PyTorch no Windows — treino ~20-40 min)")


class TranscricaoDataset(Dataset):
    def __init__(self, textos, labels, tokenizer):
        self.encodings = tokenizer(
            textos, truncation=True, padding=True,
            max_length=MAX_LEN, return_tensors="pt"
        )
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {k: v[idx] for k, v in self.encodings.items()}
        item["labels"] = self.labels[idx]
        return item


def carregar_dados():
    df = pd.read_csv(DADOS_PATH)
    df = df.dropna(subset=["texto", "label"])
    df["label"] = df["label"].str.upper().str.strip()
    df = df[df["label"].isin(LABELS)]

    label2id = {l: i for i, l in enumerate(LABELS)}
    df["label_id"] = df["label"].map(label2id)

    print(f"\nDistribuição dos rótulos:")
    print(df["label"].value_counts().to_string())
    print(f"\nTotal de exemplos: {len(df)}\n")

    return df["texto"].tolist(), df["label_id"].tolist()


def treinar():
    print("Carregando dados...")
    textos, labels = carregar_dados()

    if len(textos) < 50:
        print("AVISO: poucos exemplos rotulados. Revise o CSV antes de treinar.")
        return

    X_train, X_val, y_train, y_val = train_test_split(
        textos, labels, test_size=0.2, random_state=42, stratify=labels
    )
    print(f"Treino: {len(X_train)} | Validação: {len(X_val)}")

    print("Baixando tokenizer e modelo BERTimbau (só na 1ª vez ~500MB)...")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL, num_labels=len(LABELS)
    )
    model.to(DEVICE)

    train_ds = TranscricaoDataset(X_train, y_train, tokenizer)
    val_ds   = TranscricaoDataset(X_val,   y_val,   tokenizer)

    # num_workers=0 obrigatório no Windows para evitar erros de multiprocessing
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True,  num_workers=0)
    val_loader   = DataLoader(val_ds,   batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

    optimizer     = AdamW(model.parameters(), lr=LR)
    total_steps   = len(train_loader) * EPOCHS
    scheduler     = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=total_steps // 10,
        num_training_steps=total_steps
    )

    melhor_acc = 0.0

    for epoch in range(EPOCHS):
        # --- Treino ---
        model.train()
        total_loss = 0
        for i, batch in enumerate(train_loader):
            batch = {k: v.to(DEVICE) for k, v in batch.items()}
            outputs = model(**batch)
            loss = outputs.loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            total_loss += loss.item()

            if (i + 1) % 10 == 0:
                print(f"  Epoch {epoch+1} | Batch {i+1}/{len(train_loader)} | Loss: {loss.item():.4f}")

        avg_loss = total_loss / len(train_loader)

        # --- Validação ---
        model.eval()
        preds, trues = [], []
        with torch.no_grad():
            for batch in val_loader:
                batch  = {k: v.to(DEVICE) for k, v in batch.items()}
                logits = model(**batch).logits
                preds.extend(torch.argmax(logits, dim=-1).cpu().numpy())
                trues.extend(batch["labels"].cpu().numpy())

        acc = sum(p == t for p, t in zip(preds, trues)) / len(trues)
        print(f"\nEpoch {epoch+1}/{EPOCHS} | Loss médio: {avg_loss:.4f} | Acurácia val: {acc:.2%}")
        print(classification_report(trues, preds, target_names=LABELS, zero_division=0))

        # Salva o melhor modelo
        if acc > melhor_acc:
            melhor_acc = acc
            os.makedirs(MODEL_OUT, exist_ok=True)
            model.save_pretrained(MODEL_OUT)
            tokenizer.save_pretrained(MODEL_OUT)
            print(f"  >> Melhor modelo salvo (acc={acc:.2%})\n")

    print(f"\nTreino concluído! Melhor acurácia de validação: {melhor_acc:.2%}")
    print(f"Modelo salvo em: {MODEL_OUT}")


if __name__ == "__main__":
    treinar()
