#import de biblioteca que verifica cpf
from validate_docbr import CPF
cpf = CPF()

#verificar email (retorna true apenas se terminar com sesigoias.com.br)
def verificar_email(email):
    if email.endswith('@sesigoias.com.br'):
        return True
    return False

#verificar cpf (retora true apenas se verificado pela biblioteca)
def verificar_cpf(cpf_string):
    return cpf.validate(cpf_string)