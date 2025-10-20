from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone

User = get_user_model()


class TimestampedModel(models.Model):
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Local(TimestampedModel):
    nome = models.CharField(max_length=120)
    endereco = models.CharField(max_length=255, blank=True)
    cidade = models.CharField(max_length=120)
    estado = models.CharField(max_length=2)
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self) -> str:
        return self.nome


class Equipe(TimestampedModel):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self) -> str:
        return self.nome


class CalendarioTriagem(TimestampedModel):
    local = models.ForeignKey(Local, on_delete=models.CASCADE, related_name="calendarios_triagem")
    data = models.DateField()
    equipe = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True)
    observacoes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["data"]
        unique_together = ("local", "data")
        verbose_name = "Calendário de Triagem"
        verbose_name_plural = "Calendários de Triagem"

    def __str__(self) -> str:
        return f"{self.local} - {self.data:%d/%m/%Y}"


class CalendarioAtendimento(TimestampedModel):
    local = models.ForeignKey(Local, on_delete=models.CASCADE, related_name="calendarios_atendimento")
    data = models.DateField()
    equipe = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True)
    observacoes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["data"]
        unique_together = ("local", "data")
        verbose_name = "Calendário de Atendimento"
        verbose_name_plural = "Calendários de Atendimento"

    def __str__(self) -> str:
        return f"{self.local} - {self.data:%d/%m/%Y}"


class CalendarioEntrega(TimestampedModel):
    local = models.ForeignKey(Local, on_delete=models.CASCADE, related_name="calendarios_entrega")
    data = models.DateField()
    atendimento = models.ForeignKey(
        CalendarioAtendimento,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="calendarios_entrega",
        help_text="Associa a entrega às compras realizadas neste atendimento.",
    )
    observacoes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["data"]
        unique_together = ("local", "data")
        verbose_name = "Calendário de Entrega"
        verbose_name_plural = "Calendários de Entrega"

    def __str__(self) -> str:
        return f"{self.local} - {self.data:%d/%m/%Y}"


class Pessoa(TimestampedModel):
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=14, blank=True)
    data_nascimento = models.DateField(null=True, blank=True)
    telefone = models.CharField(max_length=20, blank=True)
    endereco = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self) -> str:
        return self.nome


class Triagem(TimestampedModel):
    pessoa = models.ForeignKey(Pessoa, on_delete=models.CASCADE, related_name="triagens")
    local = models.ForeignKey(Local, on_delete=models.CASCADE, related_name="triagens")
    data_triagem = models.DateField(default=timezone.now)
    janela_atendimento = models.CharField(max_length=100, help_text="Horário sugerido para o atendimento.")
    observacoes = models.TextField(blank=True)
    responsavel = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    calendario_atendimento = models.ForeignKey(
        CalendarioAtendimento,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Dia em que o paciente deverá comparecer para o exame.",
    )

    class Meta:
        ordering = ["-data_triagem"]

    def __str__(self) -> str:
        return f"Triagem de {self.pessoa}"


class Atendimento(TimestampedModel):
    triagem = models.OneToOneField(Triagem, on_delete=models.CASCADE, related_name="atendimento")
    local = models.ForeignKey(Local, on_delete=models.CASCADE, related_name="atendimentos")
    data_atendimento = models.DateField(default=timezone.now)
    equipe = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True)
    acuidade_od = models.CharField(max_length=50, blank=True)
    acuidade_oe = models.CharField(max_length=50, blank=True)
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["-data_atendimento"]

    def __str__(self) -> str:
        return f"Atendimento de {self.triagem.pessoa}"


class Receita(TimestampedModel):
    atendimento = models.OneToOneField(Atendimento, on_delete=models.CASCADE, related_name="receita")
    esf_od = models.CharField(max_length=20, blank=True)
    cil_od = models.CharField(max_length=20, blank=True)
    eixo_od = models.CharField(max_length=20, blank=True)
    esf_oe = models.CharField(max_length=20, blank=True)
    cil_oe = models.CharField(max_length=20, blank=True)
    eixo_oe = models.CharField(max_length=20, blank=True)
    adicao = models.CharField(max_length=20, blank=True)
    observacoes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Receita {self.atendimento.triagem.pessoa}"


class LoteLaboratorio(TimestampedModel):
    local = models.ForeignKey(Local, on_delete=models.CASCADE, related_name="lotes")
    codigo = models.CharField(max_length=50)
    data_envio = models.DateField(default=timezone.now)
    data_prevista = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=50, default="Em produção")
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["-data_envio"]

    def __str__(self) -> str:
        return f"Lote {self.codigo} - {self.local.nome}"


class Pedido(TimestampedModel):
    atendimento = models.ForeignKey(Atendimento, on_delete=models.CASCADE, related_name="pedidos")
    data_pedido = models.DateField(default=timezone.now)
    valor_total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=30,
        choices=[
            ("aberto", "Aberto"),
            ("pago", "Pago"),
            ("entregue", "Entregue"),
            ("cancelado", "Cancelado"),
        ],
        default="aberto",
    )
    observacoes = models.TextField(blank=True)
    lote = models.ForeignKey(LoteLaboratorio, on_delete=models.SET_NULL, null=True, blank=True, related_name="pedidos")

    class Meta:
        ordering = ["-data_pedido"]

    def __str__(self) -> str:
        return f"Pedido {self.id} - {self.atendimento.triagem.pessoa}"

    @property
    def saldo_pendente(self):
        total_pago = sum((p.valor for p in self.pagamentos.all()), start=Decimal("0"))
        return self.valor_total - total_pago


class Pagamento(TimestampedModel):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="pagamentos")
    data_pagamento = models.DateField(default=timezone.now)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    metodo = models.CharField(
        max_length=30,
        choices=[
            ("dinheiro", "Dinheiro"),
            ("cartao", "Cartão"),
            ("pix", "Pix"),
        ],
    )
    observacoes = models.TextField(blank=True)
    responsavel = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["-data_pagamento"]

    def __str__(self) -> str:
        return f"Pagamento {self.valor} - Pedido {self.pedido_id}"


class Entrega(TimestampedModel):
    pedido = models.OneToOneField(Pedido, on_delete=models.CASCADE, related_name="entrega")
    data_entrega = models.DateField(default=timezone.now)
    responsavel = models.CharField(max_length=100, blank=True)
    valor_recebido = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["-data_entrega"]

    def __str__(self) -> str:
        return f"Entrega {self.pedido_id}"


class Caixa(TimestampedModel):
    equipe = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name="caixas")
    data = models.DateField(default=date.today)
    saldo_inicial = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    entradas = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    saidas = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    saldo_final = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ["-data"]
        unique_together = ("equipe", "data")

    def __str__(self) -> str:
        return f"Caixa {self.equipe} - {self.data:%d/%m/%Y}"

    def atualizar_saldo(self) -> None:
        self.saldo_final = self.saldo_inicial + self.entradas - self.saidas


class Despesa(TimestampedModel):
    caixa = models.ForeignKey(Caixa, on_delete=models.CASCADE, related_name="despesas")
    data = models.DateField(default=date.today)
    descricao = models.CharField(max_length=200)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    categoria = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["-data"]

    def __str__(self) -> str:
        return self.descricao
