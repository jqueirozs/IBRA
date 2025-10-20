from __future__ import annotations

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from core import models

User = get_user_model()


class Command(BaseCommand):
    help = "Cria dados de exemplo para o ambiente local"

    def handle(self, *args, **options):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
            self.stdout.write(self.style.SUCCESS("Usuário admin criado (senha admin123)."))

        equipe_triagem, _ = models.Equipe.objects.get_or_create(nome="Triagem A")
        equipe_atendimento, _ = models.Equipe.objects.get_or_create(nome="Clínica A")
        equipe_entrega, _ = models.Equipe.objects.get_or_create(nome="Entrega A")

        local, _ = models.Local.objects.get_or_create(
            nome="UBS Centro",
            defaults={
                "cidade": "Cidade Exemplo",
                "estado": "SP",
                "endereco": "Rua Principal, 100",
                "observacoes": "Primeira ação itinerante",
            },
        )

        base_date = date.today()
        triagem_day, _ = models.CalendarioTriagem.objects.get_or_create(
            local=local,
            data=base_date,
            defaults={"equipe": equipe_triagem},
        )
        atendimento_day, _ = models.CalendarioAtendimento.objects.get_or_create(
            local=local,
            data=base_date + timedelta(days=7),
            defaults={"equipe": equipe_atendimento},
        )
        entrega_day, _ = models.CalendarioEntrega.objects.get_or_create(
            local=local,
            data=base_date + timedelta(days=21),
            defaults={"atendimento": atendimento_day},
        )

        pessoa, _ = models.Pessoa.objects.get_or_create(
            nome="João da Silva",
            defaults={
                "cpf": "000.000.000-00",
                "telefone": "(11) 99999-0000",
            },
        )

        triagem, _ = models.Triagem.objects.get_or_create(
            pessoa=pessoa,
            local=local,
            defaults={
                "janela_atendimento": "Chegar entre 08h e 09h",
                "calendario_atendimento": atendimento_day,
            },
        )

        atendimento, _ = models.Atendimento.objects.get_or_create(
            triagem=triagem,
            defaults={
                "local": local,
                "equipe": equipe_atendimento,
                "acuidade_od": "20/25",
                "acuidade_oe": "20/30",
            },
        )

        receita, _ = models.Receita.objects.get_or_create(
            atendimento=atendimento,
            defaults={
                "esf_od": "-1.00",
                "esf_oe": "-0.75",
                "adicao": "+2.00",
            },
        )

        lote, _ = models.LoteLaboratorio.objects.get_or_create(
            local=local,
            codigo="L001",
            defaults={
                "data_prevista": entrega_day.data,
                "status": "Em produção",
            },
        )

        pedido, _ = models.Pedido.objects.get_or_create(
            atendimento=atendimento,
            defaults={
                "valor_total": 250.00,
                "status": "pago",
                "lote": lote,
            },
        )

        models.Pagamento.objects.get_or_create(
            pedido=pedido,
            valor=250.00,
            defaults={
                "metodo": "dinheiro",
            },
        )

        models.Entrega.objects.get_or_create(
            pedido=pedido,
            defaults={
                "data_entrega": entrega_day.data,
                "responsavel": "Paciente",
                "valor_recebido": 0,
            },
        )

        caixa, _ = models.Caixa.objects.get_or_create(
            equipe=equipe_triagem,
            data=base_date,
            defaults={
                "saldo_inicial": 0,
                "entradas": 500,
                "saidas": 100,
            },
        )
        caixa.atualizar_saldo()
        caixa.save()

        models.Despesa.objects.get_or_create(
            caixa=caixa,
            descricao="Combustível",
            defaults={"valor": 100, "categoria": "Logística"},
        )

        self.stdout.write(self.style.SUCCESS("Dados de exemplo atualizados."))
