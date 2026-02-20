import json
import os
import re
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

TOKEN = os.getenv("TOKEN")
ARQUIVO = "dados.json"

def carregar():
    if not os.path.exists(ARQUIVO):
        return {"gastos": [], "receitas": []}
    with open(ARQUIVO, "r") as f:
        return json.load(f)

def salvar(dados):
    with open(ARQUIVO, "w") as f:
        json.dump(dados, f)

async def mensagem_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.lower()
    dados = carregar()

    # GASTO
    if "gasto" in texto or "gastei" in texto:
        valor_encontrado = re.search(r'\d+[.,]?\d*', texto)

        if not valor_encontrado:
            await update.message.reply_text("Não encontrei o valor.")
            return

        valor = float(valor_encontrado.group().replace(",", "."))

        forma = "não informado"
        if "crédito" in texto:
            forma = "cartão de crédito"
        elif "débito" in texto:
            forma = "cartão de débito"
        elif "pix" in texto:
            forma = "pix"
        elif "dinheiro" in texto:
            forma = "dinheiro"

        categoria = texto
        categoria = re.sub(r'\d+[.,]?\d*', '', categoria)
        categoria = categoria.replace("gasto", "")
        categoria = categoria.replace("gastei", "")
        categoria = categoria.replace("reais", "")
        categoria = categoria.strip()

        dados["gastos"].append({
            "valor": valor,
            "categoria": categoria,
            "forma": forma
        })

        salvar(dados)

        await update.message.reply_text(
            f"Gasto registrado:\nR${valor:.2f}\nCategoria: {categoria}\nForma: {forma}"
        )

    # RECEITA
    elif "recebi" in texto:
        valor_encontrado = re.search(r'\d+[.,]?\d*', texto)

        if not valor_encontrado:
            await update.message.reply_text("Não encontrei o valor.")
            return

        valor = float(valor_encontrado.group().replace(",", "."))

        dados["receitas"].append({"valor": valor})
        salvar(dados)

        await update.message.reply_text(f"Receita de R${valor:.2f} registrada.")

    # SALDO
    elif texto == "saldo":
        total_gastos = sum(g["valor"] for g in dados["gastos"])
        total_receitas = sum(r["valor"] for r in dados["receitas"])
        saldo = total_receitas - total_gastos

        await update.message.reply_text(
            f"Resumo atual:\nReceitas: R${total_receitas:.2f}\n"
            f"Gastos: R${total_gastos:.2f}\nSaldo: R${saldo:.2f}"
        )

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, mensagem_handler))
app.run_polling()
