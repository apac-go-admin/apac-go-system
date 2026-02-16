# APAC-GO - Sistema de Gestão

Associação de Projeto e Apoio à Comunidade Goianense

## Características

- ✅ Sistema PWA (Progressive Web App) - Funciona como app no celular
- ✅ Autenticação segura com criptografia de senhas
- ✅ Cadastro público de membros com aprovação
- ✅ Recuperação de senha por email
- ✅ Exportação de dados em PDF e XML
- ✅ Painel administrativo completo
- ✅ Gerenciamento de notícias
- ✅ Gerenciamento de administradores
- ✅ Dashboard com estatísticas

## Instalação

### Requisitos
- Python 3.8+
- pip

### Passos

1. Clone o repositório
```bash
git clone <seu-repositorio>
cd apac_go_novo
```

2. Crie um ambiente virtual
```bash
python3 -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. Instale as dependências
```bash
pip install -r requirements.txt
```

4. Execute a aplicação
```bash
python app.py
```

5. Acesse no navegador
```
http://localhost:5000
```

## Credenciais Padrão

- **Email**: sivierojf@gmail.com
- **Senha**: Admin@2025

## Estrutura do Projeto

```
apac_go_novo/
├── app.py                 # Aplicação principal
├── requirements.txt       # Dependências
├── src/
│   ├── models/           # Modelos do banco de dados
│   ├── routes/           # Rotas da API
│   ├── utils/            # Utilitários (exportação PDF/XML)
│   ├── static/           # Arquivos estáticos (HTML, CSS, JS)
│   └── database/         # Banco de dados SQLite
└── README.md
```

## API Endpoints

### Autenticação
- `POST /api/login` - Login de administrador
- `POST /api/logout` - Logout
- `GET /api/check-auth` - Verificar autenticação
- `POST /api/request-password-reset` - Solicitar recuperação de senha
- `POST /api/reset-password/<token>` - Redefinir senha

### Membros
- `GET /api/membros` - Listar membros
- `POST /api/membros` - Criar membro
- `GET /api/membros/<id>` - Obter membro
- `PUT /api/membros/<id>` - Atualizar membro
- `DELETE /api/membros/<id>` - Deletar membro
- `GET /api/membros/pendentes` - Listar pendentes
- `POST /api/membros/<id>/aprovar` - Aprovar membro
- `POST /api/membros/<id>/rejeitar` - Rejeitar membro

### Exportação
- `GET /api/exportar/membros/pdf` - Exportar lista em PDF
- `GET /api/exportar/membros/xml` - Exportar lista em XML
- `GET /api/exportar/membro/<id>/pdf` - Exportar membro em PDF
- `GET /api/exportar/membro/<id>/xml` - Exportar membro em XML

### Notícias
- `GET /api/noticias` - Listar notícias
- `POST /api/noticias` - Criar notícia
- `GET /api/noticias/<id>` - Obter notícia
- `PUT /api/noticias/<id>` - Atualizar notícia
- `DELETE /api/noticias/<id>` - Deletar notícia

### Público
- `POST /api/public/cadastro` - Cadastro público
- `GET /api/public/noticias` - Listar notícias públicas

## Deploy

### Render.com
1. Crie uma conta em https://render.com
2. Conecte seu repositório GitHub
3. Crie um novo Web Service
4. Configure:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:create_app()`
5. Adicione seu domínio personalizado

### PythonAnywhere
1. Crie uma conta em https://www.pythonanywhere.com
2. Upload dos arquivos
3. Configure o WSGI
4. Ative o site

## Configuração de Domínio

Para usar um domínio .com.br:

1. Compre o domínio em https://registro.br
2. Configure os registros DNS conforme instruções do seu provedor de hospedagem
3. Ative HTTPS/SSL (geralmente automático)

## Suporte

Para dúvidas ou problemas, entre em contato através do email da associação.

## Licença

Todos os direitos reservados © 2025 APAC-GO
