from __future__ import annotations

from django import forms
from django.contrib.auth import get_user_model

from . import models

User = get_user_model()


class LocalForm(forms.ModelForm):
    class Meta:
        model = models.Local
        fields = ["nome", "endereco", "cidade", "estado", "observacoes"]


class CalendarioTriagemForm(forms.ModelForm):
    class Meta:
        model = models.CalendarioTriagem
        fields = ["local", "data", "equipe", "observacoes"]
        widgets = {"data": forms.DateInput(attrs={"type": "date"})}


class CalendarioAtendimentoForm(forms.ModelForm):
    class Meta:
        model = models.CalendarioAtendimento
        fields = ["local", "data", "equipe", "observacoes"]
        widgets = {"data": forms.DateInput(attrs={"type": "date"})}


class CalendarioEntregaForm(forms.ModelForm):
    class Meta:
        model = models.CalendarioEntrega
        fields = ["local", "data", "atendimento", "observacoes"]
        widgets = {"data": forms.DateInput(attrs={"type": "date"})}


class PessoaForm(forms.ModelForm):
    class Meta:
        model = models.Pessoa
        fields = ["nome", "cpf", "data_nascimento", "telefone", "endereco"]
        widgets = {"data_nascimento": forms.DateInput(attrs={"type": "date"})}


class TriagemForm(forms.ModelForm):
    class Meta:
        model = models.Triagem
        fields = ["local", "data_triagem", "janela_atendimento", "observacoes", "calendario_atendimento"]
        widgets = {"data_triagem": forms.DateInput(attrs={"type": "date"})}

    def save(self, commit: bool = True) -> models.Triagem:
        triagem = super().save(commit=False)
        if not triagem.responsavel_id and self.initial.get("responsavel"):
            triagem.responsavel = self.initial["responsavel"]
        if commit:
            triagem.save()
            self.save_m2m()
        return triagem


class AtendimentoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["triagem"].queryset = models.Triagem.objects.filter(atendimento__isnull=True)

    class Meta:
        model = models.Atendimento
        fields = [
            "triagem",
            "local",
            "data_atendimento",
            "equipe",
            "acuidade_od",
            "acuidade_oe",
            "observacoes",
        ]
        widgets = {"data_atendimento": forms.DateInput(attrs={"type": "date"})}


class ReceitaForm(forms.ModelForm):
    class Meta:
        model = models.Receita
        fields = [
            "esf_od",
            "cil_od",
            "eixo_od",
            "esf_oe",
            "cil_oe",
            "eixo_oe",
            "adicao",
            "observacoes",
        ]


class PedidoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["atendimento"].queryset = models.Atendimento.objects.filter(pedidos__isnull=True)

    class Meta:
        model = models.Pedido
        fields = ["atendimento", "data_pedido", "valor_total", "status", "observacoes", "lote"]
        widgets = {"data_pedido": forms.DateInput(attrs={"type": "date"})}


class PagamentoForm(forms.ModelForm):
    class Meta:
        model = models.Pagamento
        fields = ["data_pagamento", "valor", "metodo", "observacoes"]
        widgets = {"data_pagamento": forms.DateInput(attrs={"type": "date"})}


class LoteLaboratorioForm(forms.ModelForm):
    class Meta:
        model = models.LoteLaboratorio
        fields = ["local", "codigo", "data_envio", "data_prevista", "status", "observacoes"]
        widgets = {
            "data_envio": forms.DateInput(attrs={"type": "date"}),
            "data_prevista": forms.DateInput(attrs={"type": "date"}),
        }


class EntregaForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["pedido"].queryset = models.Pedido.objects.filter(entrega__isnull=True)

    class Meta:
        model = models.Entrega
        fields = ["pedido", "data_entrega", "responsavel", "valor_recebido", "observacoes"]
        widgets = {"data_entrega": forms.DateInput(attrs={"type": "date"})}


class CaixaForm(forms.ModelForm):
    class Meta:
        model = models.Caixa
        fields = ["equipe", "data", "saldo_inicial", "entradas", "saidas"]
        widgets = {"data": forms.DateInput(attrs={"type": "date"})}

    def save(self, commit: bool = True) -> models.Caixa:
        caixa = super().save(commit=False)
        caixa.atualizar_saldo()
        if commit:
            caixa.save()
            self.save_m2m()
        return caixa


class DespesaForm(forms.ModelForm):
    class Meta:
        model = models.Despesa
        fields = ["caixa", "data", "descricao", "valor", "categoria"]
        widgets = {"data": forms.DateInput(attrs={"type": "date"})}
