// 主应用逻辑
class App {
    constructor() {
        this.currentPage = 'search';
        this.currentRule = {};
        this.keywords = [];
        this.candidates = [];
        this.currentPageNum = 1;
        this.pageSize = 20;
        this.uploadHistory = [];
        this.currentTaskId = null;
    }

    async init() {
        await this.checkConnection();
        await this.loadMappingData();
        this.setupEventListeners();
        this.setupUploadZone();
    }

    // 检查后端连接
    async checkConnection() {
        const status = await api.healthCheck();
        const statusEl = document.getElementById('connectionStatus');
        
        if (status) {
            statusEl.textContent = '已连接';
            document.querySelector('.status-dot').classList.add('connected');
        } else {
            statusEl.textContent = '未连接';
            Components.toast('无法连接到后端服务，请确保服务已启动', 'error');
        }
    }

    // 加载Mapping数据
    async loadMappingData() {
        try {
            const [titles, regions, brands] = await Promise.all([
                api.getTitles(),
                api.getRegions(),
                api.getBrands()
            ]);

            // 填充Title选项
            const titleSelect = document.getElementById('search-title');
            let titleOptions = '<option value="">选择职位...</option>';
            for (const [func, info] of Object.entries(titles.categories)) {
                info.forEach(t => {
                    titleOptions += `<option value="${t}">${t}</option>`;
                });
            }
            titleSelect.innerHTML = titleOptions;

            // 填充地区选项
            document.getElementById('search-region').innerHTML = 
                Components.renderRegionOptions(regions);

            // 填充品牌选项
            document.getElementById('search-brand').innerHTML = 
                Components.renderBrandOptions(brands);

            // 渲染Title分类
            document.getElementById('title-categories').innerHTML = 
                Components.renderTitleCategories(titles.titles, titles.categories);

        } catch (error) {
            console.error('加载Mapping数据失败:', error);
        }
    }

    // 设置事件监听
    setupEventListeners() {
        // 导航切换
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                this.switchPage(item.dataset.page);
            });
        });

        // Title选择变化
        document.getElementById('search-title').addEventListener('change', async (e) => {
            if (e.target.value) {
                await this.expandTitle(e.target.value);
            }
        });

        // 关键词回车添加
        document.getElementById('search-keyword').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.addKeyword();
            }
        });

        // API地址变化
        document.getElementById('api-url').addEventListener('change', (e) => {
            api.setBaseURL(e.target.value);
            this.checkConnection();
        });
    }

    // 设置上传区域
    setupUploadZone() {
        const zone = document.getElementById('upload-zone');
        const input = document.getElementById('file-input');

        zone.addEventListener('click', () => input.click());

        zone.addEventListener('dragover', (e) => {
            e.preventDefault();
            zone.classList.add('dragover');
        });

        zone.addEventListener('dragleave', () => {
            zone.classList.remove('dragover');
        });

        zone.addEventListener('drop', (e) => {
            e.preventDefault();
            zone.classList.remove('dragover');
            this.handleFiles(e.dataTransfer.files);
        });

        input.addEventListener('change', (e) => {
            this.handleFiles(e.target.files);
        });
    }

    // 切换页面
    switchPage(page) {
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.toggle('active', item.dataset.page === page);
        });

        document.querySelectorAll('.page').forEach(p => {
            p.classList.toggle('active', p.id === `page-${page}`);
        });

        this.currentPage = page;

        if (page === 'candidates') {
            this.loadCandidates();
        } else if (page === 'rules') {
            this.loadRules();
        }
    }

    // Title扩展
    async expandTitle(title) {
        try {
            const result = await api.expandTitle(title, 2);
            
            const expanded = [
                title,
                ...result.synonyms,
                ...result.english,
                ...result.path_to_same,
                ...result.path_to_middle,
                ...result.path_to_executive
            ];

            document.getElementById('expanded-title').innerHTML = 
                expanded.slice(1, 10).map(t => `<span class="tag">${t}</span>`).join('');

            Components.toast(`已扩展 ${expanded.length - 1} 个相关关键词`, 'success');
        } catch (error) {
            Components.toast('Title扩展失败', 'error');
        }
    }

    // 添加关键词
    addKeyword() {
        const input = document.getElementById('search-keyword');
        const keyword = input.value.trim();
        
        if (keyword && !this.keywords.includes(keyword)) {
            this.keywords.push(keyword);
            this.renderKeywords();
            input.value = '';
        }
    }

    // 渲染关键词标签
    renderKeywords() {
        document.getElementById('keyword-tags').innerHTML = this.keywords.map(k => `
            <span class="keyword-tag">
                ${k}
                <span class="remove" onclick="app.removeKeyword('${k}')">&times;</span>
            </span>
        `).join('');
    }

    // 移除关键词
    removeKeyword(keyword) {
        this.keywords = this.keywords.filter(k => k !== keyword);
        this.renderKeywords();
    }

    // 执行搜索
    async executeSearch() {
        const title = document.getElementById('search-title').value;
        const region = document.getElementById('search-region').value;
        const brand = document.getElementById('search-brand').value;
        const experience = document.getElementById('search-experience').value;
        const requireTeam = document.getElementById('search-team').checked;

        const rules = {
            title: title || null,
            region: region || null,
            brand: brand || null,
            experience_years: experience ? parseInt(experience) : null,
            keywords: this.keywords.length > 0 ? this.keywords : null,
            require_team_experience: requireTeam
        };

        this.currentRule = rules;

        try {
            const results = await api.search({
                rules,
                limit: 50
            });

            this.searchResults = results.results;
            document.getElementById('results-count').textContent = `(${results.total})`;
            document.getElementById('results-list').innerHTML = 
                results.results.length > 0 
                    ? results.results.map(c => Components.renderCandidateCard(c, true)).join('')
                    : '<div class="empty-state"><p>未找到匹配的候选人</p></div>';

            Components.toast(`找到 ${results.total} 个候选人`, 'success');

        } catch (error) {
            Components.toast('搜索失败: ' + error.message, 'error');
        }
    }

    // 清空搜索
    clearSearch() {
        document.getElementById('search-title').value = '';
        document.getElementById('search-region').value = '';
        document.getElementById('search-brand').value = '';
        document.getElementById('search-experience').value = '';
        document.getElementById('search-team').checked = false;
        document.getElementById('expanded-title').innerHTML = '';
        this.keywords = [];
        this.renderKeywords();
        document.getElementById('results-count').textContent = '(0)';
        document.getElementById('results-list').innerHTML = 
            '<div class="empty-state"><p>输入搜索条件，点击"开始搜索"</p></div>';
    }

    // 加载候选人列表
    async loadCandidates() {
        try {
            const stats = await api.getCandidatesStats();
            document.getElementById('stat-total').textContent = stats.total;
            document.getElementById('stat-active').textContent = stats.active;
            document.getElementById('stat-contacted').textContent = stats.contacted;
            document.getElementById('stat-interviewing').textContent = stats.interviewing;

            const status = document.getElementById('filter-status').value;
            const candidates = await api.getCandidates({ status, limit: this.pageSize, skip: (this.currentPageNum - 1) * this.pageSize });

            this.candidates = candidates;
            
            document.getElementById('candidates-tbody').innerHTML = 
                candidates.length > 0 
                    ? candidates.map(c => Components.renderCandidateRow(c)).join('')
                    : '<tr><td colspan="8" style="text-align:center;padding:24px;">暂无数据</td></tr>';

        } catch (error) {
            Components.showError(document.getElementById('candidates-tbody'), error.message);
        }
    }

    // 筛选候选人
    filterCandidates() {
        this.currentPageNum = 1;
        this.loadCandidates();
    }

    // 翻页
    goToPage(page) {
        this.currentPageNum = page;
        this.loadCandidates();
    }

    // 更新候选人状态
    async updateCandidateStatus(id, status) {
        try {
            await api.updateCandidate(id, { status });
            Components.toast('状态已更新', 'success');
        } catch (error) {
            Components.toast('更新失败: ' + error.message, 'error');
            this.loadCandidates();
        }
    }

    // 显示候选人详情
    async showCandidateDetail(id) {
        try {
            const candidate = await api.getCandidate(id);
            
            const modal = document.getElementById('candidate-modal');
            document.getElementById('modal-title').textContent = candidate.name;
            document.getElementById('modal-body').innerHTML = `
                <div class="detail-section">
                    <h4>基本信息</h4>
                    <p><strong>职位:</strong> ${candidate.current_title || '-'}</p>
                    <p><strong>公司:</strong> ${candidate.current_company || '-'}</p>
                    <p><strong>地区:</strong> ${candidate.current_region || '-'}</p>
                    <p><strong>工作年限:</strong> ${candidate.total_experience_years || 0}年</p>
                </div>
                <div class="detail-section">
                    <h4>联系方式</h4>
                    <p><strong>手机:</strong> ${candidate.phone || '-'}</p>
                    <p><strong>邮箱:</strong> ${candidate.email || '-'}</p>
                </div>
                <div class="detail-section">
                    <h4>教育背景</h4>
                    <p>${candidate.education_summary || '-'}</p>
                </div>
                <div class="detail-section">
                    <h4>技能标签</h4>
                    <div class="tags">
                        ${(candidate.skills || []).map(s => `<span class="tag">${s}</span>`).join('')}
                    </div>
                </div>
                <div class="detail-section">
                    <h4>状态</h4>
                    <select id="modal-status" class="form-control">
                        <option value="active" ${candidate.status === 'active' ? 'selected' : ''}>待联系</option>
                        <option value="contacted" ${candidate.status === 'contacted' ? 'selected' : ''}>已联系</option>
                        <option value="interviewing" ${candidate.status === 'interviewing' ? 'selected' : ''}>面试中</option>
                        <option value="hired" ${candidate.status === 'hired' ? 'selected' : ''}>已入职</option>
                        <option value="rejected" ${candidate.status === 'rejected' ? 'selected' : ''}>不合适</option>
                    </select>
                </div>
                <div class="detail-section">
                    <h4>备注</h4>
                    <textarea id="modal-notes" class="form-control" rows="3">${candidate.notes || ''}</textarea>
                </div>
            `;
            
            modal.dataset.candidateId = id;
            modal.classList.add('active');

        } catch (error) {
            Components.toast('加载详情失败', 'error');
        }
    }

    // 关闭弹窗
    closeModal() {
        document.getElementById('candidate-modal').classList.remove('active');
    }

    // 保存候选人状态
    async saveCandidateStatus() {
        const modal = document.getElementById('candidate-modal');
        const id = modal.dataset.candidateId;
        const status = document.getElementById('modal-status').value;
        const notes = document.getElementById('modal-notes').value;

        try {
            await api.updateCandidate(id, { status, notes });
            Components.toast('保存成功', 'success');
            this.closeModal();
            this.loadCandidates();
        } catch (error) {
            Components.toast('保存失败', 'error');
        }
    }

    // 删除候选人
    async deleteCandidate(id) {
        if (!await Components.confirm('确定要删除这个候选人吗？')) return;

        try {
            await api.deleteCandidate(id);
            Components.toast('删除成功', 'success');
            this.loadCandidates();
        } catch (error) {
            Components.toast('删除失败', 'error');
        }
    }

    // 导出结果
    async exportResults() {
        if (!this.searchResults || this.searchResults.length === 0) {
            Components.toast('没有可导出的结果', 'warning');
            return;
        }

        try {
            const ids = this.searchResults.map(c => c.id).join(',');
            const blob = await api.exportExcel({ candidate_ids: ids });
            
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `候选人搜索结果_${Date.now()}.xlsx`;
            a.click();
            URL.revokeObjectURL(url);

            Components.toast('导出成功', 'success');
        } catch (error) {
            Components.toast('导出失败', 'error');
        }
    }

    // 导出全部候选人
    async exportAllCandidates() {
        try {
            const blob = await api.exportExcel();
            
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `候选人列表_${Date.now()}.xlsx`;
            a.click();
            URL.revokeObjectURL(url);

            Components.toast('导出成功', 'success');
        } catch (error) {
            Components.toast('导出失败', 'error');
        }
    }

    // 处理文件上传
    async handleFiles(files) {
        if (files.length === 0) return;

        const progress = document.getElementById('upload-progress');
        const progressFill = document.getElementById('progress-fill');
        const progressText = document.getElementById('progress-text');
        
        progress.style.display = 'block';
        
        for (let i = 0; i < files.length; i++) {
            const file = files[i];
            progressText.textContent = `上传中 ${i + 1}/${files.length}: ${file.name}`;
            progressFill.style.width = `${((i + 1) / files.length) * 100}%`;

            try {
                const result = await api.uploadResume(file);
                this.uploadHistory.unshift({ filename: file.name, status: 'success', id: result.id });
            } catch (error) {
                this.uploadHistory.unshift({ filename: file.name, status: 'error', message: error.message });
            }
        }

        this.renderUploadHistory();
        progress.style.display = 'none';
        Components.toast(`上传完成: ${this.uploadHistory.filter(h => h.status === 'success').length}/${files.length}`, 'success');
    }

    // 渲染上传历史
    renderUploadHistory() {
        document.getElementById('upload-list').innerHTML = 
            this.uploadHistory.map(h => Components.renderUploadItem(h)).join('') || 
            '<p style="color:#64748B;text-align:center;">暂无上传记录</p>';
    }

    // 选择Title
    selectTitle(title) {
        document.getElementById('search-title').value = title;
        this.expandTitle(title);
    }

    // 保存当前规则
    showCreateRuleModal() {
        if (Object.keys(this.currentRule).length === 0) {
            Components.toast('请先执行一次搜索', 'warning');
            return;
        }
        document.getElementById('rule-modal').classList.add('active');
    }

    // 关闭规则弹窗
    closeRuleModal() {
        document.getElementById('rule-modal').classList.remove('active');
        document.getElementById('rule-name').value = '';
        document.getElementById('rule-description').value = '';
    }

    // 保存规则
    async saveRule() {
        const name = document.getElementById('rule-name').value.trim();
        const description = document.getElementById('rule-description').value.trim();

        if (!name) {
            Components.toast('请输入规则名称', 'warning');
            return;
        }

        try {
            await api.createRule({
                name,
                description,
                rules: this.currentRule
            });

            Components.toast('规则保存成功', 'success');
            this.closeRuleModal();
            this.loadRules();
        } catch (error) {
            Components.toast('保存失败', 'error');
        }
    }

    // 加载规则列表
    async loadRules() {
        try {
            const rules = await api.getRules();
            document.getElementById('rules-list').innerHTML = 
                rules.length > 0 
                    ? rules.map(r => `
                        <div class="rule-card" onclick="app.loadRule(${r.id})">
                            <div class="name">${r.name}</div>
                            <div class="desc">${r.description || '无描述'}</div>
                            <div class="meta">使用 ${r.use_count} 次</div>
                        </div>
                    `).join('')
                    : '<p style="color:#64748B;text-align:center;">暂无保存的规则</p>';
        } catch (error) {
            console.error('加载规则失败:', error);
        }
    }

    // 加载规则
    async loadRule(id) {
        try {
            const rule = await api.getRules().then(rules => rules.find(r => r.id === id));
            if (rule && rule.rules) {
                const r = rule.rules;
                document.getElementById('search-title').value = r.title || '';
                document.getElementById('search-region').value = r.region || '';
                document.getElementById('search-experience').value = r.experience_years || '';
                document.getElementById('search-team').checked = r.require_team_experience || false;
                
                this.keywords = r.keywords || [];
                this.renderKeywords();
                
                this.currentRule = r;
                
                await api.useRule(id);
                Components.toast('规则已加载', 'success');
            }
        } catch (error) {
            Components.toast('加载规则失败', 'error');
        }
    }

    // 开始采集
    async startScraping() {
        const platforms = Array.from(document.querySelectorAll('.platform-item input[type="checkbox"]:checked'))
            .map(cb => cb.dataset.platform);
        
        if (platforms.length === 0) {
            Components.toast('请选择至少一个平台', 'warning');
            return;
        }

        const title = document.getElementById('search-title').value;
        const region = document.getElementById('search-region').value;
        const maxCount = parseInt(document.getElementById('max-count').value) || 100;

        const keywords = {
            title: title || null,
            region: region || null,
            keywords: this.keywords.length > 0 ? this.keywords : null
        };

        try {
            const result = await api.startScrape({
                ...keywords,
                platforms,
                max_count: maxCount
            });

            this.currentTaskId = result.task_id;
            Components.toast('采集任务已启动', 'success');
            
            this.monitorScrapeTask(result.task_id);

        } catch (error) {
            Components.toast('启动采集失败: ' + error.message, 'error');
        }
    }

    // 监控采集任务
    async monitorScrapeTask(taskId) {
        const checkStatus = async () => {
            try {
                const status = await api.getScrapeStatus(taskId);
                
                if (status.status === 'completed') {
                    Components.toast('采集完成！', 'success');
                    this.showScrapeResults(status.results);
                } else if (status.status === 'failed') {
                    Components.toast('采集失败: ' + (status.error || '未知错误'), 'error');
                } else {
                    setTimeout(checkStatus, 2000);
                }
            } catch (error) {
                console.error('监控任务失败:', error);
            }
        };

        checkStatus();
    }

    // 显示采集结果
    showScrapeResults(results) {
        let totalCandidates = 0;
        let allCandidates = [];

        for (const [platform, data] of Object.entries(results)) {
            if (data.candidates) {
                totalCandidates += data.count;
                allCandidates = allCandidates.concat(data.candidates.map(c => ({
                    ...c,
                    source: platform
                })));
            }
        }

        if (allCandidates.length > 0 && confirm(`采集到 ${totalCandidates} 个候选人，是否导入到数据库？`)) {
            this.importScrapeResults(allCandidates);
        }
    }

    // 导入采集结果
    async importScrapeResults(candidates) {
        try {
            const result = await api.importCandidates(candidates);
            Components.toast(`成功导入 ${result.count} 个候选人`, 'success');
            this.loadCandidates();
        } catch (error) {
            Components.toast('导入失败: ' + error.message, 'error');
        }
    }

    // 停止采集
    async stopScraping() {
        if (!this.currentTaskId) {
            Components.toast('没有正在运行的采集任务', 'warning');
            return;
        }

        try {
            await api.stopScrape(this.currentTaskId);
            Components.toast('采集任务已停止', 'success');
        } catch (error) {
            Components.toast('停止失败: ' + error.message, 'error');
        }
    }

    // 保存Cookie配置
    async saveCookie(platform) {
        const input = document.querySelector(`input[data-platform="${platform}"][data-field="cookie"]`) ||
                      document.querySelector(`input[data-platform="${platform}"][data-field="token"]`);
        
        if (!input) return;

        const value = input.value.trim();
        if (!value) {
            Components.toast('请输入Cookie/Token', 'warning');
            return;
        }

        try {
            await api.updateCookie(platform, value);
            Components.toast(`${platform} Cookie已保存`, 'success');
        } catch (error) {
            Components.toast('保存失败: ' + error.message, 'error');
        }
    }

    // 保存采集配置
    async saveScraperConfig() {
        const interval = parseInt(document.getElementById('request-interval').value);
        const maxCount = parseInt(document.getElementById('max-count').value);

        try {
            await api.updateScraperConfig({
                min_interval: interval,
                max_requests_per_minute: Math.floor(60000 / interval)
            });
            Components.toast('配置已保存', 'success');
        } catch (error) {
            Components.toast('保存失败: ' + error.message, 'error');
        }
    }

    // 导出数据库
    async exportDatabase() {
        Components.toast('数据库导出功能开发中...', 'info');
    }

    // 导入数据库
    async importDatabase() {
        Components.toast('数据库导入功能开发中...', 'info');
    }

    // 清空数据库
    async clearDatabase() {
        if (!await Components.confirm('确定要清空所有数据吗？此操作不可恢复！')) return;
        Components.toast('数据库清空功能开发中...', 'info');
    }
}

const app = new App();
document.addEventListener('DOMContentLoaded', () => app.init());
