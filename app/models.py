from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    CPF = models.CharField(max_length=11)
    votou = models.BooleanField(default=False)
    # Adicione outros campos aqui se necessário
    def __str__(self):
        return self.username

    def ja_votou(self):
        return self.votou

    def votar(self):
        self.votou = True
        self.save()


# Create your models here.
class Logomarca(models.Model):
    nome = models.CharField(max_length=100)
    imagem = models.ImageField(upload_to='logomarcas/imagem')
    descricao = models.CharField(max_length=255, null=True, blank=True)
    votos = models.IntegerField(default=0)

    def __str__(self):
        return self.nome

    @classmethod
    def listar_logomarcas(cls):
        return cls.objects.all()

    @classmethod
    def adicionar_logomarca(cls, nome, imagem, descricao=None):
        logomarca = cls(nome=nome, imagem=imagem, descricao=descricao)
        logomarca.save()
        return logomarca

    def editar_logomarca(self, nome=None, imagem=None, descricao=None):
        if nome:
            self.nome = nome
        if imagem:
            self.imagem = imagem
        if descricao:
            self.descricao = descricao
        self.save()

    @classmethod
    def obter_logomarca_por_id(cls, id):
        return cls.objects.get(id=id)

    def excluir_logomarca(self):
        self.delete()

    def votar(self):
        self.votos += 1
        self.save()

