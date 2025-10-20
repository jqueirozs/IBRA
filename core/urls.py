from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("locais/", views.LocalListView.as_view(), name="local_list"),
    path("locais/novo/", views.LocalCreateView.as_view(), name="local_create"),
    path("equipes/", views.EquipeListView.as_view(), name="equipe_list"),
    path("equipes/nova/", views.EquipeCreateView.as_view(), name="equipe_create"),
    path("pessoas/", views.PessoaListView.as_view(), name="pessoa_list"),
    path("pessoas/nova/", views.PessoaCreateView.as_view(), name="pessoa_create"),
    path("triagens/", views.TriagemListView.as_view(), name="triagem_list"),
    path("triagens/nova/", views.triagem_create, name="triagem_create"),
    path("atendimentos/", views.AtendimentoListView.as_view(), name="atendimento_list"),
    path("atendimentos/novo/", views.atendimento_create, name="atendimento_create"),
    path("pedidos/", views.PedidoListView.as_view(), name="pedido_list"),
    path("pedidos/novo/", views.pedido_create, name="pedido_create"),
    path("lotes/", views.LoteListView.as_view(), name="lote_list"),
    path("lotes/novo/", views.LoteCreateView.as_view(), name="lote_create"),
    path("entregas/", views.EntregaListView.as_view(), name="entrega_list"),
    path("entregas/nova/", views.entrega_create, name="entrega_create"),
    path("caixas/", views.CaixaListView.as_view(), name="caixa_list"),
    path("caixas/novo/", views.caixa_create, name="caixa_create"),
    path("despesas/nova/", views.despesa_create, name="despesa_create"),
    path("calendarios/triagem/novo/", views.CalendarioTriagemCreateView.as_view(), name="calendario_triagem_create"),
    path("calendarios/atendimento/novo/", views.CalendarioAtendimentoCreateView.as_view(), name="calendario_atendimento_create"),
    path("calendarios/entrega/novo/", views.CalendarioEntregaCreateView.as_view(), name="calendario_entrega_create"),
    path("pdf/triagem/<int:triagem_id>/", views.recibo_triagem_pdf, name="recibo_triagem_pdf"),
    path("pdf/atendimento/<int:atendimento_id>/", views.ficha_atendimento_pdf, name="ficha_atendimento_pdf"),
    path("pdf/pedido/<int:pedido_id>/", views.pedido_pdf, name="pedido_pdf"),
    path("pdf/entrega/<int:entrega_id>/", views.entrega_pdf, name="entrega_pdf"),
]
