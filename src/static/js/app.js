// Estado Global
const app = {
    currentUser: null,
    userType: null,
    membros: [],
    noticias: [],
    admins: [],
    editingMemberId: null
};

// Inicialização
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    registerServiceWorker();
    setupEventListeners();
});

// Verificar Autenticação
async function checkAuth() {
    try {
        const response = await fetch('/api/check-auth');
        const data = await response.json();
        
        if (data.authenticated) {
            app.currentUser = data.admin || data.membro;
            app.userType = data.tipo;
            showDashboard();
            loadDashboardData();
        } else {
            showLogin();
        }
    } catch (error) {
        console.error('Erro ao verificar autenticação:', error);
        showLogin();
    }
}

// Setup Event Listeners
function setupEventListeners() {
    // Login
    document.getElementById('login-form')?.addEventListener('submit', handleLogin);
    
    // Cadastro Público
    document.getElementById('cadastro-form')?.addEventListener('submit', handleCadastroPublico);
    
    // Recuperação de Senha
    document.getElementById('recuperar-form')?.addEventListener('submit', handleRecuperarSenha);
    
    // Formulário de Membro
    document.getElementById('form-membro')?.addEventListener('submit', handleSalvarMembro);
    
    // Busca de Membros
    document.getElementById('membros-busca')?.addEventListener('input', (e) => {
        buscarMembros(e.target.value);
    });
}

// ===== LOGIN =====
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            app.currentUser = data.admin;
            app.userType = 'admin';
            showDashboard();
            loadDashboardData();
            showAlert('Login realizado com sucesso!', 'success');
        } else {
            showAlert(data.error || 'Erro ao fazer login', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

// ===== CADASTRO PÚBLICO =====
async function handleCadastroPublico(e) {
    e.preventDefault();
    
    const membro = {
        nome: document.getElementById('cad-nome').value,
        email: document.getElementById('cad-email').value,
        telefone: document.getElementById('cad-telefone').value,
        cpf: document.getElementById('cad-cpf').value,
        rg: document.getElementById('cad-rg').value,
        data_nascimento: document.getElementById('cad-data-nasc').value,
        profissao: document.getElementById('cad-profissao').value,
        endereco: document.getElementById('cad-endereco').value,
        numero: document.getElementById('cad-numero').value,
        complemento: document.getElementById('cad-complemento').value,
        bairro: document.getElementById('cad-bairro').value,
        cidade: document.getElementById('cad-cidade').value,
        estado: document.getElementById('cad-estado').value,
        cep: document.getElementById('cad-cep').value
    };
    
    try {
        const response = await fetch('/api/public/cadastro', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(membro)
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Cadastro realizado com sucesso! Aguarde aprovação.', 'success');
            document.getElementById('cadastro-form').reset();
            setTimeout(() => showLogin(), 2000);
        } else {
            showAlert(data.error || 'Erro ao cadastrar', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

// ===== RECUPERAÇÃO DE SENHA =====
async function handleRecuperarSenha(e) {
    e.preventDefault();
    
    const email = document.getElementById('recuperar-email').value;
    
    try {
        const response = await fetch('/api/request-password-reset', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, tipo: 'admin' })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Link de recuperação enviado para seu email!', 'success');
            document.getElementById('recuperar-form').reset();
            setTimeout(() => showLogin(), 2000);
        } else {
            showAlert(data.error || 'Erro ao solicitar recuperação', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

// ===== NAVEGAÇÃO =====
function showScreen(screenId) {
    document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
    document.getElementById(screenId).classList.add('active');
}

function showLogin() {
    showScreen('login-screen');
    app.currentUser = null;
    app.userType = null;
}

function showCadastroPublico() {
    showScreen('cadastro-screen');
}

function showRecuperarSenha() {
    showScreen('recuperar-screen');
}

function showDashboard() {
    showScreen('dashboard-screen');
    showContent('dashboard-content');
}

function showMembros() {
    showContent('membros-content');
    loadMembros();
}

function showNoticias() {
    showContent('noticias-content');
    loadNoticias();
}

function showAdmins() {
    showContent('admins-content');
    loadAdmins();
}

function showContent(contentId) {
    document.querySelectorAll('.content-section').forEach(s => s.classList.remove('active'));
    document.getElementById(contentId).classList.add('active');
}

// ===== DASHBOARD =====
async function loadDashboardData() {
    try {
        const response = await fetch('/api/membros/stats');
        const stats = await response.json();
        
        document.getElementById('stat-total-membros').textContent = stats.total;
        document.getElementById('stat-aprovados').textContent = stats.aprovados;
        document.getElementById('stat-pendentes').textContent = stats.pendentes;
        document.getElementById('stat-ativos').textContent = stats.ativos;
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
    }
}

// ===== MEMBROS =====
async function loadMembros() {
    try {
        const response = await fetch('/api/membros');
        const membros = await response.json();
        app.membros = membros;
        renderMembros(membros);
    } catch (error) {
        console.error('Erro ao carregar membros:', error);
        showAlert('Erro ao carregar membros', 'error');
    }
}

function renderMembros(membros) {
    const list = document.getElementById('membros-list');
    
    if (membros.length === 0) {
        list.innerHTML = '<p class="text-center">Nenhum membro cadastrado</p>';
        return;
    }
    
    list.innerHTML = membros.map(m => `
        <div class="member-card">
            <div class="card-header">
                <div>
                    <h3 class="card-title">${m.nome}</h3>
                    <p style="font-size: 12px; color: #666; margin-top: 4px;">${m.email}</p>
                </div>
                <div class="card-actions">
                    <button class="btn-edit" onclick="editarMembro(${m.id})">Editar</button>
                    <button class="btn-delete" onclick="deletarMembro(${m.id})">Deletar</button>
                    <button class="btn btn-secondary" onclick="exportarMembroPDF(${m.id})">PDF</button>
                    <button class="btn btn-secondary" onclick="exportarMembroXML(${m.id})">XML</button>
                </div>
            </div>
            <div class="card-info">
                <div class="info-item">
                    <span class="info-label">Telefone</span>
                    <span class="info-value">${m.telefone || '-'}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">CPF</span>
                    <span class="info-value">${m.cpf || '-'}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Cidade/UF</span>
                    <span class="info-value">${m.cidade || '-'}/${m.estado || '-'}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Status</span>
                    <span class="status-badge ${m.aprovado ? 'status-approved' : 'status-pending'}">
                        ${m.aprovado ? 'Aprovado' : 'Pendente'}
                    </span>
                </div>
            </div>
            ${!m.aprovado ? `
                <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #ddd;">
                    <button class="btn-approve" onclick="aprovarMembro(${m.id})">Aprovar</button>
                    <button class="btn-delete" onclick="rejeitarMembro(${m.id})" style="margin-left: 10px;">Rejeitar</button>
                </div>
            ` : ''}
        </div>
    `).join('');
}

function buscarMembros(termo) {
    const filtrados = app.membros.filter(m =>
        m.nome.toLowerCase().includes(termo.toLowerCase()) ||
        m.email.toLowerCase().includes(termo.toLowerCase()) ||
        (m.cpf && m.cpf.includes(termo))
    );
    renderMembros(filtrados);
}

function showAdicionarMembro() {
    app.editingMemberId = null;
    document.getElementById('modal-membro-title').textContent = 'Adicionar Membro';
    document.getElementById('form-membro').reset();
    document.getElementById('modal-membro').classList.add('active');
}

function editarMembro(id) {
    const membro = app.membros.find(m => m.id === id);
    if (!membro) return;
    
    app.editingMemberId = id;
    document.getElementById('modal-membro-title').textContent = 'Editar Membro';
    document.getElementById('form-membro-nome').value = membro.nome;
    document.getElementById('form-membro-email').value = membro.email;
    document.getElementById('form-membro-telefone').value = membro.telefone || '';
    document.getElementById('form-membro-cpf').value = membro.cpf || '';
    document.getElementById('form-membro-cidade').value = membro.cidade || '';
    document.getElementById('form-membro-estado').value = membro.estado || '';
    document.getElementById('modal-membro').classList.add('active');
}

async function handleSalvarMembro(e) {
    e.preventDefault();
    
    const membro = {
        nome: document.getElementById('form-membro-nome').value,
        email: document.getElementById('form-membro-email').value,
        telefone: document.getElementById('form-membro-telefone').value,
        cpf: document.getElementById('form-membro-cpf').value,
        cidade: document.getElementById('form-membro-cidade').value,
        estado: document.getElementById('form-membro-estado').value
    };
    
    try {
        const url = app.editingMemberId 
            ? `/api/membros/${app.editingMemberId}`
            : '/api/membros';
        const method = app.editingMemberId ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(membro)
        });
        
        if (response.ok) {
            showAlert(app.editingMemberId ? 'Membro atualizado!' : 'Membro criado!', 'success');
            closeModalMembro();
            loadMembros();
            loadDashboardData();
        } else {
            const data = await response.json();
            showAlert(data.error || 'Erro ao salvar', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

async function deletarMembro(id) {
    if (!confirm('Tem certeza que deseja deletar este membro?')) return;
    
    try {
        const response = await fetch(`/api/membros/${id}`, { method: 'DELETE' });
        
        if (response.ok) {
            showAlert('Membro deletado!', 'success');
            loadMembros();
            loadDashboardData();
        } else {
            showAlert('Erro ao deletar membro', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

async function aprovarMembro(id) {
    try {
        const response = await fetch(`/api/membros/${id}/aprovar`, { method: 'POST' });
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Membro aprovado! Senha temporária: ' + data.senha_temporaria, 'success');
            loadMembros();
            loadDashboardData();
        } else {
            showAlert(data.error || 'Erro ao aprovar', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

async function rejeitarMembro(id) {
    if (!confirm('Tem certeza que deseja rejeitar este cadastro?')) return;
    
    try {
        const response = await fetch(`/api/membros/${id}/rejeitar`, { method: 'POST' });
        
        if (response.ok) {
            showAlert('Cadastro rejeitado!', 'success');
            loadMembros();
            loadDashboardData();
        } else {
            showAlert('Erro ao rejeitar', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

function closeModalMembro() {
    document.getElementById('modal-membro').classList.remove('active');
    app.editingMemberId = null;
}

// ===== EXPORTAÇÃO =====
async function exportarMembrosJSON() {
    try {
        const response = await fetch('/api/exportar/membros/pdf');
        if (response.ok) {
            const blob = await response.blob();
            downloadFile(blob, 'membros_apac_go.pdf');
            showAlert('PDF exportado com sucesso!', 'success');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao exportar PDF', 'error');
    }
}

async function exportarMembrosXML() {
    try {
        const response = await fetch('/api/exportar/membros/xml');
        if (response.ok) {
            const blob = await response.blob();
            downloadFile(blob, 'membros_apac_go.xml');
            showAlert('XML exportado com sucesso!', 'success');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao exportar XML', 'error');
    }
}

async function exportarMembroPDF(id) {
    try {
        const response = await fetch(`/api/exportar/membro/${id}/pdf`);
        if (response.ok) {
            const blob = await response.blob();
            downloadFile(blob, `membro_${id}.pdf`);
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao exportar PDF', 'error');
    }
}

async function exportarMembroXML(id) {
    try {
        const response = await fetch(`/api/exportar/membro/${id}/xml`);
        if (response.ok) {
            const blob = await response.blob();
            downloadFile(blob, `membro_${id}.xml`);
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao exportar XML', 'error');
    }
}

function downloadFile(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}

// ===== NOTÍCIAS =====
async function loadNoticias() {
    try {
        const response = await fetch('/api/noticias');
        const noticias = await response.json();
        app.noticias = noticias;
        renderNoticias(noticias);
    } catch (error) {
        console.error('Erro ao carregar notícias:', error);
        showAlert('Erro ao carregar notícias', 'error');
    }
}

function renderNoticias(noticias) {
    const list = document.getElementById('noticias-list');
    
    if (noticias.length === 0) {
        list.innerHTML = '<p class="text-center">Nenhuma notícia cadastrada</p>';
        return;
    }
    
    list.innerHTML = noticias.map(n => `
        <div class="noticia-card">
            <div class="card-header">
                <div>
                    <h3 class="card-title">${n.titulo}</h3>
                    <p style="font-size: 12px; color: #666; margin-top: 4px;">${n.subtitulo || ''}</p>
                </div>
                <div class="card-actions">
                    <button class="btn-edit" onclick="editarNoticia(${n.id})">Editar</button>
                    <button class="btn-delete" onclick="deletarNoticia(${n.id})">Deletar</button>
                </div>
            </div>
            <div class="card-info">
                <div class="info-item">
                    <span class="info-label">Status</span>
                    <span class="status-badge ${n.publicada ? 'status-approved' : 'status-pending'}">
                        ${n.publicada ? 'Publicada' : 'Rascunho'}
                    </span>
                </div>
                <div class="info-item">
                    <span class="info-label">Visualizações</span>
                    <span class="info-value">${n.visualizacoes}</span>
                </div>
            </div>
        </div>
    `).join('');
}

function showAdicionarNoticia() {
    // TODO: Implementar modal de notícia
    showAlert('Funcionalidade em desenvolvimento', 'warning');
}

function editarNoticia(id) {
    // TODO: Implementar edição de notícia
    showAlert('Funcionalidade em desenvolvimento', 'warning');
}

async function deletarNoticia(id) {
    if (!confirm('Tem certeza que deseja deletar esta notícia?')) return;
    
    try {
        const response = await fetch(`/api/noticias/${id}`, { method: 'DELETE' });
        
        if (response.ok) {
            showAlert('Notícia deletada!', 'success');
            loadNoticias();
        } else {
            showAlert('Erro ao deletar notícia', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

// ===== ADMINISTRADORES =====
async function loadAdmins() {
    try {
        const response = await fetch('/api/admins');
        const admins = await response.json();
        app.admins = admins;
        renderAdmins(admins);
    } catch (error) {
        console.error('Erro ao carregar admins:', error);
        showAlert('Erro ao carregar administradores', 'error');
    }
}

function renderAdmins(admins) {
    const list = document.getElementById('admins-list');
    
    if (admins.length === 0) {
        list.innerHTML = '<p class="text-center">Nenhum administrador cadastrado</p>';
        return;
    }
    
    list.innerHTML = admins.map(a => `
        <div class="admin-card">
            <div class="card-header">
                <div>
                    <h3 class="card-title">${a.nome}</h3>
                    <p style="font-size: 12px; color: #666; margin-top: 4px;">${a.email}</p>
                </div>
                <div class="card-actions">
                    <button class="btn-edit" onclick="editarAdmin(${a.id})">Editar</button>
                    ${a.id !== app.currentUser.id ? `<button class="btn-delete" onclick="deletarAdmin(${a.id})">Deletar</button>` : ''}
                </div>
            </div>
            <div class="card-info">
                <div class="info-item">
                    <span class="info-label">Tipo</span>
                    <span class="status-badge ${a.is_super_admin ? 'status-approved' : 'status-pending'}">
                        ${a.is_super_admin ? 'Super Admin' : 'Admin'}
                    </span>
                </div>
                <div class="info-item">
                    <span class="info-label">Status</span>
                    <span class="status-badge ${a.ativo ? 'status-active' : 'status-inactive'}">
                        ${a.ativo ? 'Ativo' : 'Inativo'}
                    </span>
                </div>
            </div>
        </div>
    `).join('');
}

function showAdicionarAdmin() {
    showAlert('Funcionalidade em desenvolvimento', 'warning');
}

function editarAdmin(id) {
    showAlert('Funcionalidade em desenvolvimento', 'warning');
}

async function deletarAdmin(id) {
    if (!confirm('Tem certeza que deseja deletar este administrador?')) return;
    
    try {
        const response = await fetch(`/api/admins/${id}`, { method: 'DELETE' });
        
        if (response.ok) {
            showAlert('Administrador deletado!', 'success');
            loadAdmins();
        } else {
            showAlert('Erro ao deletar administrador', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

// ===== LOGOUT =====
async function logout() {
    try {
        await fetch('/api/logout', { method: 'POST' });
        app.currentUser = null;
        app.userType = null;
        showLogin();
        showAlert('Logout realizado com sucesso', 'success');
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao fazer logout', 'error');
    }
}

// ===== UTILITÁRIOS =====
function showAlert(message, type = 'info') {
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    
    const container = document.querySelector('.container') || document.body;
    container.insertBefore(alert, container.firstChild);
    
    setTimeout(() => alert.remove(), 4000);
}

// ===== PWA =====
function registerServiceWorker() {
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('sw.js').catch(err => {
            console.log('Service Worker registration failed:', err);
        });
    }
}

// Função para criar/editar notícia com imagem
function showFormNoticia(noticia = null) {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h2>${noticia ? 'Editar Notícia' : 'Nova Notícia'}</h2>
                <button class="btn-close" onclick="this.closest('.modal-overlay').remove()">×</button>
            </div>
            <form id="form-noticia" enctype="multipart/form-data">
                <div class="form-group">
                    <label>Título *</label>
                    <input type="text" name="titulo" value="${noticia?.titulo || ''}" required>
                </div>
                <div class="form-group">
                    <label>Subtítulo</label>
                    <input type="text" name="subtitulo" value="${noticia?.subtitulo || ''}">
                </div>
                <div class="form-group">
                    <label>Conteúdo *</label>
                    <textarea name="conteudo" required>${noticia?.conteudo || ''}</textarea>
                </div>
                <div class="form-group">
                    <label>Imagem da Notícia</label>
                    <input type="file" name="imagem" accept="image/*">
                    ${noticia?.imagem ? `<p style="font-size: 12px; color: #666;">Imagem atual: ${noticia.imagem}</p>` : ''}
                </div>
                <div class="form-group">
                    <label>
                        <input type="checkbox" name="publicada" ${noticia?.publicada ? 'checked' : ''}>
                        Publicar agora
                    </label>
                </div>
                <div class="form-actions">
                    <button type="submit" class="btn-primary">Salvar Notícia</button>
                    <button type="button" class="btn-secondary" onclick="this.closest('.modal-overlay').remove()">Cancelar</button>
                </div>
            </form>
        </div>
    `;
    document.body.appendChild(modal);
    
    document.getElementById('form-noticia').addEventListener('submit', (e) => {
        handleSalvarNoticia(e, noticia?.id, modal);
    });
}

async function handleSalvarNoticia(e, noticiaId = null, modal) {
    e.preventDefault();
    
    const formData = new FormData(document.getElementById('form-noticia'));
    
    try {
        const url = noticiaId ? `/api/noticias/${noticiaId}` : '/api/noticias';
        const method = noticiaId ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method: method,
            body: formData
        });
        
        if (response.ok) {
            showAlert(noticiaId ? 'Notícia atualizada!' : 'Notícia criada!', 'success');
            modal.remove();
            loadNoticias();
        } else {
            const data = await response.json();
            showAlert(data.error || 'Erro ao salvar notícia', 'error');
        }
    } catch (error) {
        console.error('Erro:', error);
        showAlert('Erro ao conectar ao servidor', 'error');
    }
}

function editarNoticia(id) {
    const noticia = app.noticias.find(n => n.id === id);
    if (noticia) {
        showFormNoticia(noticia);
    }
}

function showAdicionarNoticia() {
    showFormNoticia();
}
