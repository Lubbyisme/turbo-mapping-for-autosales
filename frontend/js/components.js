// UI组件
class Components {
    // 显示加载状态
    static showLoading(element) {
        element.innerHTML = `
            <div class="loading">
                <div class="spinner"></div>
                <p>加载中...</p>
            </div>
        `;
    }

    // 显示空状态
    static showEmpty(element, message = '暂无数据') {
        element.innerHTML = `
            <div class="empty-state">
                <p>${message}</p>
            </div>
        `;
    }

    // 显示错误
    static showError(element, message) {
        element.innerHTML = `
            <div class="error-state">
                <p>❌ ${message}</p>
            </div>
        `;
    }

    // 渲染候选人卡片
    static renderCandidateCard(candidate, showScore = false) {
        const score = candidate.match_score ? `${candidate.match_score}分` : '';
        const scoreClass = candidate.match_score >= 80 ? 'high' : candidate.match_score >= 60 ? 'medium' : 'low';
        
        return `
            <div class="result-card" onclick="app.showCandidateDetail(${candidate.id})">
                <div class="name">
                    ${candidate.name || '未知'}
                    ${score ? `<span class="score ${scoreClass}">${score}</span>` : ''}
                </div>
                <div class="info">
                    ${candidate.current_title || '未知职位'} · ${candidate.current_company || '未知公司'}
                </div>
                <div class="info">
                    ${candidate.current_region || '未知地区'} · ${candidate.total_experience_years || 0}年经验
                </div>
                ${candidate.matched_keywords && candidate.matched_keywords.length > 0 ? `
                    <div class="tags">
                        ${candidate.matched_keywords.slice(0, 3).map(k => `<span class="tag">${k}</span>`).join('')}
                    </div>
                ` : ''}
            </div>
        `;
    }

    // 渲染候选人表格行
    static renderCandidateRow(candidate) {
        const statusLabels = {
            'active': '待联系',
            'contacted': '已联系',
            'interviewing': '面试中',
            'hired': '已入职',
            'rejected': '不合适'
        };
        
        return `
            <tr>
                <td>${candidate.name || '未知'}</td>
                <td>${candidate.current_title || '-'}</td>
                <td>${candidate.current_company || '-'}</td>
                <td>${candidate.current_region || '-'}</td>
                <td>${candidate.total_experience_years || 0}年</td>
                <td>
                    <select class="status-select" onchange="app.updateCandidateStatus(${candidate.id}, this.value)">
                        <option value="active" ${candidate.status === 'active' ? 'selected' : ''}>待联系</option>
                        <option value="contacted" ${candidate.status === 'contacted' ? 'selected' : ''}>已联系</option>
                        <option value="interviewing" ${candidate.status === 'interviewing' ? 'selected' : ''}>面试中</option>
                        <option value="hired" ${candidate.status === 'hired' ? 'selected' : ''}>已入职</option>
                        <option value="rejected" ${candidate.status === 'rejected' ? 'selected' : ''}>不合适</option>
                    </select>
                </td>
                <td>${candidate.source || '-'}</td>
                <td>
                    <button class="btn btn-small" onclick="app.showCandidateDetail(${candidate.id})">查看</button>
                    <button class="btn btn-small btn-danger" onclick="app.deleteCandidate(${candidate.id})">删除</button>
                </td>
            </tr>
        `;
    }

    // 渲染分页
    static renderPagination(current, total, onPageChange) {
        if (total <= 1) return '';
        
        let html = '';
        for (let i = 1; i <= total; i++) {
            html += `<button class="${i === current ? 'active' : ''}" onclick="app.goToPage(${i})">${i}</button>`;
        }
        return html;
    }

    // 渲染Title分类
    static renderTitleCategories(titles, categories) {
        let html = '';
        
        for (const [func, info] of Object.entries(categories)) {
            const funcNames = {
                'front': '前台（销售类）',
                'middle': '中台（市场类）',
                'back': '后台（管理类）',
                'executive': '高管类'
            };
            
            html += `
                <div class="title-category">
                    <h4>${funcNames[func] || func}</h4>
                    <div class="title-list">
                        ${info.titles.map(t => `<span class="title-item" onclick="app.selectTitle('${t}')">${t}</span>`).join('')}
                    </div>
                </div>
            `;
        }
        
        return html;
    }

    // 渲染区域选项
    static renderRegionOptions(regions) {
        let html = '<option value="">选择地区...</option>';
        
        for (const [region, provinces] of Object.entries(regions)) {
            html += `<option value="${region}">${region}</option>`;
        }
        
        return html;
    }

    // 渲染品牌选项
    static renderBrandOptions(brands) {
        let html = '<option value="">选择品牌...</option>';
        
        for (const [category, brandList] of Object.entries(brands)) {
            html += `<optgroup label="${category}">`;
            brandList.forEach(brand => {
                html += `<option value="${brand}">${brand}</option>`;
            });
            html += '</optgroup>';
        }
        
        return html;
    }

    // 渲染上传历史项
    static renderUploadItem(result) {
        const statusIcon = result.status === 'success' ? '✅' : '❌';
        return `
            <div class="upload-item">
                <div class="name">${statusIcon} ${result.filename}</div>
                <div class="status">
                    ${result.status === 'success' ? '解析成功' : result.message || '解析失败'}
                    ${result.id ? ` (ID: ${result.id})` : ''}
                </div>
            </div>
        `;
    }

    // Toast通知
    static toast(message, type = 'info') {
        const colors = {
            success: '#10B981',
            error: '#EF4444',
            warning: '#F59E0B',
            info: '#667EEA'
        };
        
        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            padding: 12px 24px;
            background: ${colors[type]};
            color: white;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 9999;
            animation: slideIn 0.3s ease;
        `;
        toast.textContent = message;
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }

    // 确认对话框
    static confirm(message) {
        return new Promise(resolve => {
            const confirmed = window.confirm(message);
            resolve(confirmed);
        });
    }
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    .spinner {
        width: 32px;
        height: 32px;
        border: 3px solid #E2E8F0;
        border-top-color: #667EEA;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    .loading {
        text-align: center;
        padding: 48px;
    }
    .error-state {
        text-align: center;
        padding: 24px;
        color: #EF4444;
    }
    .status-select {
        padding: 4px 8px;
        border: 1px solid #E2E8F0;
        border-radius: 4px;
        font-size: 12px;
    }
`;
document.head.appendChild(style);
