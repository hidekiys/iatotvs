"""
Treina o modelo combinando dados mockados + dados reais rotulados.

Melhorias:
  - Lazy tokenization: tokeniza por batch, nao tudo de uma vez (sem travamento inicial)
  - Limite por classe: MAX_POR_CLASSE exemplos para controlar tempo de treino
  - Balanceamento automatico entre classes

Execução:
    py -3.11 treino/treinar_combinado.py
"""

import os
import sys
# Força flush imediato de todos os prints
sys.stdout.reconfigure(line_buffering=True)
import glob
import pandas as pd
import torch
from torch.optim import AdamW
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    get_linear_schedule_with_warmup,
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

DADOS_DIR      = "data/rotulados"
MODEL_OUT      = "models/bertimbau_finetuned"
BASE_MODEL     = "neuralmind/bert-base-portuguese-cased"

LABELS         = ["NEUTRO", "GATILHO_COMPRA", "INSATISFACAO", "OPORTUNIDADE"]
MAX_POR_CLASSE = 5000   # ~20k total — treino em ~2-3h na CPU
EPOCHS         = 4
BATCH_SIZE     = 16
MAX_LEN        = 128
LR             = 2e-5

DEVICE = torch.device("cpu")


class TranscricaoDataset(Dataset):
    """Tokeniza em mini-batches de 512 — rápido e sem explodir a RAM."""
    def __init__(self, textos, labels, tokenizer):
        print(f"  Tokenizando {len(textos)} exemplos em batches...")
        all_ids, all_masks = [], []
        CHUNK = 512
        for i in range(0, len(textos), CHUNK):
            enc = tokenizer(
                textos[i:i+CHUNK],
                truncation=True, padding="max_length",
                max_length=MAX_LEN, return_tensors="pt"
            )
            all_ids.append(enc["input_ids"])
            all_masks.append(enc["attention_mask"])
            if (i // CHUNK + 1) % 5 == 0:
                print(f"    {min(i+CHUNK, len(textos))}/{len(textos)} tokenizados...")
        self.input_ids      = torch.cat(all_ids,   dim=0)
        self.attention_mask = torch.cat(all_masks, dim=0)
        self.labels         = torch.tensor(labels, dtype=torch.long)
        print(f"  Tokenizacao concluida.")

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return {
            "input_ids":      self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels":         self.labels[idx],
        }


def carregar_todos_csvs():
    arquivos = glob.glob(os.path.join(DADOS_DIR, "*.csv"))
    if not arquivos:
        raise FileNotFoundError(f"Nenhum CSV em {DADOS_DIR}")

    frames = []
    for arq in arquivos:
        # Lê no máximo 25k linhas de cada CSV para evitar travamento
        df = pd.read_csv(arq, nrows=25000)
        if "texto" in df.columns and "label" in df.columns:
            frames.append(df[["texto", "label"]])
            print(f"  + {os.path.basename(arq)}: {len(df)} exemplos")

    df = pd.concat(frames, ignore_index=True)
    df = df.dropna(subset=["texto", "label"])
    df["label"] = df["label"].str.upper().str.strip()
    df = df[df["label"].isin(LABELS)]
    df = df.drop_duplicates(subset=["texto"])

    # Limita por classe + balanceia
    partes = []
    for label in LABELS:
        sub = df[df["label"] == label]
        if len(sub) > MAX_POR_CLASSE:
            sub = sub.sample(n=MAX_POR_CLASSE, random_state=42)
        partes.append(sub)

    df = pd.concat(partes).sample(frac=1, random_state=42).reset_index(drop=True)

    print(f"\nDataset balanceado ({MAX_POR_CLASSE} max/classe):")
    print(df["label"].value_counts().to_string())

    label2id = {l: i for i, l in enumerate(LABELS)}
    return df["texto"].tolist(), df["label"].map(label2id).tolist()


def treinar():
    print("Carregando CSVs...")
    textos, labels = carregar_todos_csvs()

    X_train, X_val, y_train, y_val = train_test_split(
        textos, labels, test_size=0.2, random_state=42, stratify=labels
    )
    print(f"\nTreino: {len(X_train)} | Validacao: {len(X_val)}")

    modelo_inicial = MODEL_OUT if os.path.exists(MODEL_OUT) else BASE_MODEL
    print(f"Carregando modelo: {modelo_inicial}\n")

    tokenizer = AutoTokenizer.from_pretrained(modelo_inicial)
    model = AutoModelForSequenceClassification.from_pretrained(
        modelo_inicial, num_labels=len(LABELS), ignore_mismatched_sizes=True
    )
    model.to(DEVICE)

    train_ds = TranscricaoDataset(X_train, y_train, tokenizer)
    val_ds   = TranscricaoDataset(X_val,   y_val,   tokenizer)

    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True,  num_workers=0)
    val_loader   = DataLoader(val_ds,   batch_size=BATCH_SIZE, shuffle=False, num_workers=0)

    print(f"Batches por epoca: {len(train_loader)}")
    print(f"Tempo estimado por epoca: ~{len(train_loader) * 2 // 60} min na CPU\n")

    optimizer   = AdamW(model.parameters(), lr=LR)
    total_steps = len(train_loader) * EPOCHS
    scheduler   = get_linear_schedule_with_warmup(
        optimizer, num_warmup_steps=total_steps // 10, num_training_steps=total_steps
    )

    melhor_acc = 0.0

    for epoch in range(EPOCHS):
        model.train()
        total_loss = 0
        for i, batch in enumerate(train_loader):
            batch   = {k: v.to(DEVICE) for k, v in batch.items()}
            outputs = model(**batch)
            loss    = outputs.loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad()
            total_loss += loss.item()

            if (i + 1) % 50 == 0:
                pct = (i + 1) / len(train_loader) * 100
                print(f"  Epoch {epoch+1}/{EPOCHS} | Batch {i+1}/{len(train_loader)} ({pct:.0f}%) | Loss: {loss.item():.4f}")

        avg_loss = total_loss / len(train_loader)

        model.eval()
        preds, trues = [], []
        with torch.no_grad():
            for batch in val_loader:
                batch  = {k: v.to(DEVICE) for k, v in batch.items()}
                logits = model(**batch).logits
                preds.extend(torch.argmax(logits, dim=-1).cpu().numpy())
                trues.extend(batch["labels"].cpu().numpy())

        acc = sum(p == t for p, t in zip(preds, trues)) / len(trues)
        print(f"\nEpoch {epoch+1}/{EPOCHS} | Loss: {avg_loss:.4f} | Acuracia: {acc:.2%}")
        print(classification_report(trues, preds, target_names=LABELS, zero_division=0))

        if acc > melhor_acc:
            melhor_acc = acc
            os.makedirs(MODEL_OUT, exist_ok=True)
            model.save_pretrained(MODEL_OUT, safe_serialization=False)
            tokenizer.save_pretrained(MODEL_OUT)
            print(f"  >> Melhor modelo salvo (acc={acc:.2%})\n")

    print(f"\nTreino concluido! Melhor acuracia: {melhor_acc:.2%}")
    print(f"Modelo salvo em: {MODEL_OUT}")


if __name__ == "__main__":
    treinar()
