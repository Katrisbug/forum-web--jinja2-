from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates


# CRIAÇÃO DA APLICAÇÃO
app = FastAPI()


# ARQUIVOS ESTÁTICOS (CSS, JS, IMG)
app.mount("/static", StaticFiles(directory="static"), name="static")


# TEMPLATES HTML
templates = Jinja2Templates(directory="templates")

# DADOS
posts = [
    {
        "id": 1,
        "titulo": "Meu primeiro post",
        "resumo": "Resumo do primeiro post",
        "conteudo": "Conteúdo completo do primeiro post",
        "autor": "Carlos"
    }
]

# Próximo ID disponível
proximo_id = 2

# FUNÇÃO AUXILIAR
def buscar_post(post_id: int):
    # Procura um post pelo ID.
    return next((post for post in posts if post["id"] == post_id), None)


# PÁGINA INICIAL (GET /)
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    # Lista todos os posts.
    return templates.TemplateResponse(
        name="index.html",
        request={"request": request},
        context={"posts": posts}
    )

# VISUALIZAR POST (GET /post/{id})
@app.get("/post/{post_id}", response_class=HTMLResponse)
async def view_post(request: Request, post_id: int):
    # Mostra um post específico.
    post = buscar_post(post_id)

    if not post:
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(
        name="post.html",
        request={"request": request},
        context={"post": post}
    )

# FORMULÁRIO DE CRIAÇÃO (GET /create)
@app.get("/create", response_class=HTMLResponse)
async def create_form(request: Request):
    # Exibe o formulário de criação.
    return templates.TemplateResponse(
        name="create.html",
        request={"request": request}
    )

# CRIAR POST (POST /create)
@app.post("/create")
async def create_post(request: Request):
    # Recebe dados do formulário e cria um post.
    global proximo_id

    form = await request.form()

    novo_post = {
        "id": proximo_id,
        "titulo": form.get("titulo"),
        "resumo": form.get("resumo"),
        "conteudo": form.get("conteudo"),
        "autor": form.get("autor")
    }

    posts.append(novo_post)
    proximo_id += 1

    return RedirectResponse(url="/", status_code=303)


# FORMULÁRIO DE EDIÇÃO (GET /edit/{id})
@app.get("/edit/{post_id}", response_class=HTMLResponse)
async def edit_form(request: Request, post_id: int):
    # Exibe formulário preenchido.
    post = buscar_post(post_id)

    if not post:
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(
        name="edit.html",
        request={"request": request},
        context={"post": post}
    )


# SALVAR EDIÇÃO (POST /edit/{id})
@app.post("/edit/{post_id}")
async def edit_post(request: Request, post_id: int):
    # Atualiza um post existente.
    post = buscar_post(post_id)

    if not post:
        return RedirectResponse(url="/", status_code=303)

    form = await request.form()

    post["titulo"] = form.get("titulo")
    post["resumo"] = form.get("resumo")
    post["conteudo"] = form.get("conteudo")
    post["autor"] = form.get("autor")

    return RedirectResponse(url="/", status_code=303)


# EXCLUIR POST (POST /delete/{id})
@app.post("/delete/{post_id}")
async def delete_post(post_id: int):
    # Remove um post da lista.
    global posts
    posts = [post for post in posts if post["id"] != post_id]

    return RedirectResponse(url="/", status_code=303)