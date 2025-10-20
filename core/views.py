from __future__ import annotations

from datetime import date
from io import BytesIO

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import FileResponse, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

from . import forms, models


class LocalListView(LoginRequiredMixin, ListView):
    model = models.Local
    template_name = "core/local_list.html"
    context_object_name = "locais"


class LocalCreateView(LoginRequiredMixin, CreateView):
    model = models.Local
    form_class = forms.LocalForm
    template_name = "core/form.html"
    success_url = reverse_lazy("core:local_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Novo Local"
        return context


class EquipeListView(LoginRequiredMixin, ListView):
    model = models.Equipe
    template_name = "core/equipe_list.html"
    context_object_name = "equipes"


class EquipeCreateView(LoginRequiredMixin, CreateView):
    model = models.Equipe
    fields = ["nome", "descricao"]
    template_name = "core/form.html"
    success_url = reverse_lazy("core:equipe_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Nova Equipe"
        return context


class PessoaListView(LoginRequiredMixin, ListView):
    model = models.Pessoa
    template_name = "core/pessoa_list.html"
    context_object_name = "pessoas"
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().order_by("nome")


class PessoaCreateView(LoginRequiredMixin, CreateView):
    model = models.Pessoa
    form_class = forms.PessoaForm
    template_name = "core/form.html"
    success_url = reverse_lazy("core:pessoa_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Nova Pessoa"
        return context


class TriagemListView(LoginRequiredMixin, ListView):
    model = models.Triagem
    template_name = "core/triagem_list.html"
    context_object_name = "triagens"
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related("pessoa", "local")


class AtendimentoListView(LoginRequiredMixin, ListView):
    model = models.Atendimento
    template_name = "core/atendimento_list.html"
    context_object_name = "atendimentos"
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related("triagem__pessoa", "local", "equipe")


class PedidoListView(LoginRequiredMixin, ListView):
    model = models.Pedido
    template_name = "core/pedido_list.html"
    context_object_name = "pedidos"
    paginate_by = 20

    def get_queryset(self):
        return super().get_queryset().select_related("atendimento__triagem__pessoa", "lote")


class LoteListView(LoginRequiredMixin, ListView):
    model = models.LoteLaboratorio
    template_name = "core/lote_list.html"
    context_object_name = "lotes"


class LoteCreateView(LoginRequiredMixin, CreateView):
    model = models.LoteLaboratorio
    form_class = forms.LoteLaboratorioForm
    template_name = "core/form.html"
    success_url = reverse_lazy("core:lote_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Novo Lote"
        return context


class EntregaListView(LoginRequiredMixin, ListView):
    model = models.Entrega
    template_name = "core/entrega_list.html"
    context_object_name = "entregas"

    def get_queryset(self):
        return super().get_queryset().select_related("pedido__atendimento__triagem__pessoa")


class CaixaListView(LoginRequiredMixin, ListView):
    model = models.Caixa
    template_name = "core/caixa_list.html"
    context_object_name = "caixas"

    def get_queryset(self):
        return super().get_queryset().select_related("equipe")


class CalendarioTriagemCreateView(LoginRequiredMixin, CreateView):
    model = models.CalendarioTriagem
    form_class = forms.CalendarioTriagemForm
    template_name = "core/form.html"
    success_url = reverse_lazy("core:dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Novo dia de Triagem"
        return context


class CalendarioAtendimentoCreateView(LoginRequiredMixin, CreateView):
    model = models.CalendarioAtendimento
    form_class = forms.CalendarioAtendimentoForm
    template_name = "core/form.html"
    success_url = reverse_lazy("core:dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Novo dia de Atendimento"
        return context


class CalendarioEntregaCreateView(LoginRequiredMixin, CreateView):
    model = models.CalendarioEntrega
    form_class = forms.CalendarioEntregaForm
    template_name = "core/form.html"
    success_url = reverse_lazy("core:dashboard")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["titulo"] = "Novo dia de Entrega"
        return context


@login_required
def dashboard(request: HttpRequest) -> HttpResponse:
    locais = models.Local.objects.prefetch_related(
        "calendarios_triagem", "calendarios_atendimento", "calendarios_entrega"
    )
    context = {
        "locais": locais,
    }
    return render(request, "core/dashboard.html", context)


@login_required
def triagem_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        pessoa_form = forms.PessoaForm(request.POST, prefix="pessoa")
        triagem_form = forms.TriagemForm(
            request.POST, prefix="triagem", initial={"responsavel": request.user}
        )
        if pessoa_form.is_valid() and triagem_form.is_valid():
            pessoa = pessoa_form.save()
            triagem = triagem_form.save(commit=False)
            triagem.pessoa = pessoa
            triagem.responsavel = request.user
            triagem.save()
            messages.success(request, "Triagem registrada com sucesso!")
            return redirect("core:triagem_list")
    else:
        pessoa_form = forms.PessoaForm(prefix="pessoa")
        triagem_form = forms.TriagemForm(prefix="triagem", initial={"data_triagem": date.today()})
    context = {"pessoa_form": pessoa_form, "triagem_form": triagem_form, "titulo": "Nova Triagem"}
    return render(request, "core/triagem_form.html", context)


@login_required
def atendimento_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        atendimento_form = forms.AtendimentoForm(request.POST, prefix="atendimento")
        receita_form = forms.ReceitaForm(request.POST, prefix="receita")
        if atendimento_form.is_valid() and receita_form.is_valid():
            atendimento = atendimento_form.save()
            receita = receita_form.save(commit=False)
            receita.atendimento = atendimento
            receita.save()
            messages.success(request, "Atendimento registrado!")
            return redirect("core:atendimento_list")
    else:
        atendimento_form = forms.AtendimentoForm(prefix="atendimento")
        receita_form = forms.ReceitaForm(prefix="receita")
    context = {
        "atendimento_form": atendimento_form,
        "receita_form": receita_form,
        "titulo": "Novo Atendimento",
    }
    return render(request, "core/atendimento_form.html", context)


@login_required
def pedido_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        pedido_form = forms.PedidoForm(request.POST, prefix="pedido")
        pagamento_form = forms.PagamentoForm(request.POST, prefix="pagamento")
        if pedido_form.is_valid() and pagamento_form.is_valid():
            pedido = pedido_form.save()
            pagamento = pagamento_form.save(commit=False)
            pagamento.pedido = pedido
            pagamento.responsavel = request.user
            pagamento.save()
            if pedido.saldo_pendente <= 0:
                pedido.status = "pago"
                pedido.save(update_fields=["status"])
            messages.success(request, "Pedido registrado!")
            return redirect("core:pedido_list")
    else:
        pedido_form = forms.PedidoForm(prefix="pedido")
        pagamento_form = forms.PagamentoForm(prefix="pagamento")
    context = {
        "pedido_form": pedido_form,
        "pagamento_form": pagamento_form,
        "titulo": "Novo Pedido",
    }
    return render(request, "core/pedido_form.html", context)


@login_required
def entrega_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = forms.EntregaForm(request.POST)
        if form.is_valid():
            entrega = form.save()
            pedido = entrega.pedido
            pedido.status = "entregue"
            pedido.save()
            messages.success(request, "Entrega registrada!")
            return redirect("core:entrega_list")
    else:
        form = forms.EntregaForm()
    return render(request, "core/form.html", {"form": form, "titulo": "Registrar Entrega"})


@login_required
def caixa_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = forms.CaixaForm(request.POST)
        if form.is_valid():
            caixa = form.save()
            messages.success(request, "Caixa criado!")
            return redirect("core:caixa_list")
    else:
        form = forms.CaixaForm(initial={"data": date.today()})
    return render(request, "core/form.html", {"form": form, "titulo": "Novo Caixa"})


@login_required
def despesa_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = forms.DespesaForm(request.POST)
        if form.is_valid():
            despesa = form.save()
            caixa = despesa.caixa
            caixa.saidas += despesa.valor
            caixa.atualizar_saldo()
            caixa.save()
            messages.success(request, "Despesa registrada!")
            return redirect("core:caixa_list")
    else:
        form = forms.DespesaForm(initial={"data": date.today()})
    return render(request, "core/form.html", {"form": form, "titulo": "Nova Despesa"})


def _build_pdf_response(title: str, linhas: list[str]) -> FileResponse:
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    p.setFont("Helvetica-Bold", 14)
    p.drawString(2 * cm, height - 2 * cm, title)
    p.setFont("Helvetica", 11)

    y = height - 3 * cm
    for linha in linhas:
        p.drawString(2 * cm, y, linha)
        y -= 0.8 * cm
        if y < 2 * cm:
            p.showPage()
            p.setFont("Helvetica", 11)
            y = height - 2 * cm

    p.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f"{title.lower().replace(' ', '_')}.pdf")


@login_required
def recibo_triagem_pdf(request: HttpRequest, triagem_id: int) -> FileResponse:
    triagem = get_object_or_404(models.Triagem, pk=triagem_id)
    linhas = [
        f"Paciente: {triagem.pessoa.nome}",
        f"Local: {triagem.local.nome}",
        f"Data da triagem: {triagem.data_triagem:%d/%m/%Y}",
        f"Janela de atendimento: {triagem.janela_atendimento}",
        f"Equipe: {triagem.calendario_atendimento.equipe if triagem.calendario_atendimento else '-'}",
    ]
    return _build_pdf_response("Recibo de Triagem", linhas)


@login_required
def ficha_atendimento_pdf(request: HttpRequest, atendimento_id: int) -> FileResponse:
    atendimento = get_object_or_404(models.Atendimento, pk=atendimento_id)
    receita = getattr(atendimento, "receita", None)
    linhas = [
        f"Paciente: {atendimento.triagem.pessoa.nome}",
        f"Data do atendimento: {atendimento.data_atendimento:%d/%m/%Y}",
        f"Acuidade OD: {atendimento.acuidade_od}",
        f"Acuidade OE: {atendimento.acuidade_oe}",
        f"Observações: {atendimento.observacoes}",
    ]
    if receita:
        linhas.extend(
            [
                "Receita:",
                f"  OD: esf {receita.esf_od} cil {receita.cil_od} eixo {receita.eixo_od}",
                f"  OE: esf {receita.esf_oe} cil {receita.cil_oe} eixo {receita.eixo_oe}",
                f"  Adição: {receita.adicao}",
            ]
        )
    return _build_pdf_response("Ficha de Atendimento", linhas)


@login_required
def pedido_pdf(request: HttpRequest, pedido_id: int) -> FileResponse:
    pedido = get_object_or_404(models.Pedido, pk=pedido_id)
    pagamentos = pedido.pagamentos.all()
    linhas = [
        f"Paciente: {pedido.atendimento.triagem.pessoa.nome}",
        f"Data do pedido: {pedido.data_pedido:%d/%m/%Y}",
        f"Valor total: R$ {pedido.valor_total:.2f}",
        f"Status: {pedido.get_status_display()}",
        f"Lote: {pedido.lote.codigo if pedido.lote else '-'}",
    ]
    for pagamento in pagamentos:
        linhas.append(
            f"Pagamento em {pagamento.data_pagamento:%d/%m/%Y} - {pagamento.get_metodo_display()} - R$ {pagamento.valor:.2f}"
        )
    return _build_pdf_response("Pedido", linhas)


@login_required
def entrega_pdf(request: HttpRequest, entrega_id: int) -> FileResponse:
    entrega = get_object_or_404(models.Entrega, pk=entrega_id)
    linhas = [
        f"Paciente: {entrega.pedido.atendimento.triagem.pessoa.nome}",
        f"Data da entrega: {entrega.data_entrega:%d/%m/%Y}",
        f"Responsável: {entrega.responsavel}",
        f"Valor recebido: R$ {entrega.valor_recebido:.2f}",
        f"Observações: {entrega.observacoes}",
    ]
    return _build_pdf_response("Comprovante de Entrega", linhas)
