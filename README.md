# Coleta Hub

O **Coleta Hub** é uma plataforma web desenvolvida para facilitar a troca de figurinhas entre colecionadores. O sistema permite cadastrar usuários, registrar figurinhas que possuem ou precisam, encontrar sugestões de trocas, enviar e responder solicitações e conversar com outros usuários após a aceitação de uma troca. O objetivo é tornar a experiência de completar álbuns mais simples, organizada e acessível.

## 🚀 Começando

Estas instruções permitem obter uma cópia do projeto e executá-lo em uma máquina local para fins de desenvolvimento e testes.

### 📋 Pré-requisitos

Para executar o Coleta Hub, são necessárias as seguintes ferramentas:

- **Python 3:** linguagem utilizada no desenvolvimento do sistema.
- **Flask:** framework responsável pela aplicação web.
- **PostgreSQL:** sistema de gerenciamento do banco de dados.
- **Psycopg:** biblioteca utilizada para conectar o Python ao PostgreSQL.
- **Git:** ferramenta para obter e atualizar o código-fonte.
- **Editor de código:** recomenda-se o Visual Studio Code.

Também é necessário ter acesso a um banco de dados PostgreSQL e configurar as variáveis de ambiente utilizadas pela aplicação.

### 🔧 Instalação

**1. Clone o repositório**

```bash
git clone https://github.com/vaquinha-12/ColetaHub.git
```

**2. Entre na pasta do projeto**

```bash
cd ColetaHub
```

**3. Crie um ambiente virtual**

```bash
python -m venv venv
```

**4. Ative o ambiente virtual**

No Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

**5. Instale as dependências**

Caso o projeto tenha o arquivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

**6. Configure as variáveis de ambiente**

Crie ou configure o arquivo `.env` com as informações necessárias para a aplicação:

```env
SECRET_KEY=sua_chave_secreta
DATABASE_URL=sua_url_de_conexao_postgresql
```

Não compartilhe esse arquivo publicamente, pois ele contém informações de acesso ao sistema e ao banco de dados.

**7. Execute a aplicação**

```bash
python app.py
```

Após iniciar o servidor, acesse pelo navegador o endereço local informado pelo Flask, normalmente:

```text
http://127.0.0.1:5000
```

## ⚙️ Executando os testes

Os testes são importantes para verificar se as funcionalidades do Coleta Hub estão funcionando corretamente e se alterações no código não comprometem recursos já existentes.

A validação do sistema deve contemplar:

- Cadastro e autenticação de usuários.
- Registro de figurinhas que o usuário possui e precisa.
- Exibição de sugestões de troca.
- Envio, aceitação e recusa de solicitações.
- Confirmação da conclusão de uma troca pelos participantes.
- Acesso às conversas e envio de mensagens.
- Funcionamento da interface em computadores, tablets e celulares.

Os testes automatizados devem ser executados conforme a configuração e os arquivos de teste implementados no projeto.

### 🔩 Análise dos testes de ponta a ponta

Os testes de ponta a ponta verificam o funcionamento do sistema considerando o fluxo completo de utilização, desde o acesso do usuário até a realização de uma troca.

Eles ajudam a identificar problemas na integração entre as páginas, as rotas do Flask e o banco de dados.

Exemplos de cenários que devem ser verificados:

```text
- Realizar cadastro de um novo usuário.
- Fazer login no sistema.
- Cadastrar figurinhas.
- Encontrar sugestões de troca.
- Enviar uma solicitação.
- Aceitar uma solicitação.
- Enviar mensagens pelo chat.
- Confirmar a conclusão da troca.
```

### ⌨️ Testes de estilo de codificação

Os testes de estilo de codificação têm como objetivo verificar a organização e a padronização do código-fonte.

Eles ajudam a manter o projeto mais legível, organizado e fácil de atualizar.

Podem verificar aspectos como:

```text
- Organização e identação do código Python.
- Padronização dos nomes de variáveis e funções.
- Identificação de erros de sintaxe.
- Organização dos arquivos e pastas.
- Boas práticas de desenvolvimento.
```

## 📦 Implantação

O Coleta Hub utiliza o Vercel para hospedagem da aplicação e um banco de dados PostgreSQL hospedado na nuvem.

Para realizar a implantação, é necessário:

1. Manter o código atualizado no repositório GitHub.
2. Configurar o projeto na plataforma Vercel.
3. Configurar as variáveis de ambiente necessárias.
4. Configurar a conexão com o banco de dados PostgreSQL.
5. Verificar se a aplicação está funcionando corretamente após a implantação.

As informações de conexão e as chaves secretas devem ser configuradas diretamente nas variáveis de ambiente da plataforma de hospedagem, nunca publicadas no repositório.

## 🛠️ Construído com

As principais tecnologias e ferramentas utilizadas no desenvolvimento do Coleta Hub foram:

- [Python](https://www.python.org/) - Linguagem de programação utilizada no back-end.
- [Flask](https://flask.palletsprojects.com/) - Framework utilizado para desenvolver a aplicação web.
- [PostgreSQL](https://www.postgresql.org/) - Sistema de gerenciamento do banco de dados.
- [Psycopg](https://www.psycopg.org/) - Biblioteca utilizada para conectar a aplicação ao PostgreSQL.
- [HTML5](https://developer.mozilla.org/pt-BR/docs/Web/HTML) - Estrutura das páginas.
- [CSS3](https://developer.mozilla.org/pt-BR/docs/Web/CSS) - Estilização e responsividade da interface.
- [JavaScript](https://developer.mozilla.org/pt-BR/docs/Web/JavaScript) - Recursos de interação nas páginas.
- [Git](https://git-scm.com/) - Controle de versão.
- [GitHub](https://github.com/) - Hospedagem e gerenciamento do código-fonte.
- [Vercel](https://vercel.com/) - Hospedagem da aplicação.

## 🖇️ Colaborando

Contribuições e sugestões de melhorias são bem-vindas. Para colaborar com o projeto, recomenda-se utilizar o GitHub para acompanhar as alterações e manter o código organizado.

## 📌 Versão

O projeto encontra-se em desenvolvimento. As atualizações são realizadas por meio do repositório GitHub.

Repositório: [Coleta Hub](https://github.com/vaquinha-12/ColetaHub)

## ✒️ Autor

- **Davi Berger** - Desenvolvimento do projeto, implementação das funcionalidades, integração com o banco de dados e documentação.

## 📄 Licença

A licença do projeto ainda foi definida .

## 🎁 Expressões de gratidão

- Agradecimento à professora Marisa pelo acompanhamento durante o desenvolvimento do projeto.
- Agradecimento às aulas de empreendedorismo, que contribuíram para a escolha da ideia e o desenvolvimento da solução.
- Agradecimento a todos que contribuíram com sugestões e apoio durante a construção do Coleta Hub.

---

Desenvolvido com dedicação para facilitar a troca de figurinhas entre colecionadores. 💙
