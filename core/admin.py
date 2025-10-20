from django.contrib import admin

from . import models


@admin.register(models.Local)
class LocalAdmin(admin.ModelAdmin):
    list_display = ("nome", "cidade", "estado")
    search_fields = ("nome", "cidade")


@admin.register(models.Equipe)
class EquipeAdmin(admin.ModelAdmin):
    list_display = ("nome", "descricao")


@admin.register(models.CalendarioTriagem)
class CalendarioTriagemAdmin(admin.ModelAdmin):
    list_display = ("local", "data", "equipe")
    list_filter = ("local",)


@admin.register(models.CalendarioAtendimento)
class CalendarioAtendimentoAdmin(admin.ModelAdmin):
    list_display = ("local", "data", "equipe")
    list_filter = ("local",)


@admin.register(models.CalendarioEntrega)
class CalendarioEntregaAdmin(admin.ModelAdmin):
    list_display = ("local", "data", "atendimento")
    list_filter = ("local",)


@admin.register(models.Pessoa)
class PessoaAdmin(admin.ModelAdmin):
    list_display = ("nome", "cpf", "telefone")
    search_fields = ("nome", "cpf")


@admin.register(models.Triagem)
class TriagemAdmin(admin.ModelAdmin):
    list_display = ("pessoa", "local", "data_triagem", "janela_atendimento")
    list_filter = ("local",)


@admin.register(models.Atendimento)
class AtendimentoAdmin(admin.ModelAdmin):
    list_display = ("triagem", "local", "data_atendimento")
    list_filter = ("local",)


@admin.register(models.Receita)
class ReceitaAdmin(admin.ModelAdmin):
    list_display = ("atendimento", "esf_od", "esf_oe", "adicao")


@admin.register(models.Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "atendimento", "data_pedido", "valor_total", "status")
    list_filter = ("status",)


@admin.register(models.Pagamento)
class PagamentoAdmin(admin.ModelAdmin):
    list_display = ("pedido", "valor", "metodo", "data_pagamento")


@admin.register(models.LoteLaboratorio)
class LoteAdmin(admin.ModelAdmin):
    list_display = ("codigo", "local", "data_envio", "data_prevista", "status")


@admin.register(models.Entrega)
class EntregaAdmin(admin.ModelAdmin):
    list_display = ("pedido", "data_entrega", "responsavel", "valor_recebido")


@admin.register(models.Caixa)
class CaixaAdmin(admin.ModelAdmin):
    list_display = ("equipe", "data", "saldo_final")


@admin.register(models.Despesa)
class DespesaAdmin(admin.ModelAdmin):
    list_display = ("descricao", "caixa", "valor", "categoria")
