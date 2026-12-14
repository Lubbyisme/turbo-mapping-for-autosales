class PopupManager {
  constructor() {
    this.analysisData = null;
    this.init();
  }

  init() {
    this.requestAnalysis();
  }

  async requestAnalysis() {
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      
      if (!tab.url || !this.isResumeSite(tab.url)) {
        this.showNoData();
        return;
      }

      const response = await chrome.tabs.sendMessage(tab.id, { action: 'getAnalysis' });
      
      if (response && response.analysis) {
        this.analysisData = response;
        this.renderAnalysis(response);
      } else {
        this.showNoData();
      }
    } catch (error) {
      this.showNoData();
    }
  }

  isResumeSite(url) {
    const resumeDomains = ['liepin.com', 'zhipin.com', '51job.com', 'boss直聘', '智联招聘', '猎聘'];
    return resumeDomains.some(domain => url.includes(domain));
  }

  renderAnalysis(data) {
    const analysis = data.analysis;
    const resume = data.resume;
    const scoreColor = this.getScoreColor(analysis.score);

    const html = `
      <div class="status-card">
        <div class="status-title">📊 匹配评分</div>
        <div class="score-display">
          <div class="score-circle" style="background: conic-gradient(${scoreColor} ${analysis.score * 3.6}deg, #e5e7eb ${analysis.score * 3.6}deg)">
            <div class="score-inner">
              <span class="score-value">${analysis.score}</span>
              <span class="score-label">分</span>
            </div>
          </div>
          <div class="summary-text">${analysis.summary}</div>
        </div>
      </div>

      <div class="status-card">
        <div class="status-title">📋 候选人信息</div>
        <div style="font-size: 13px; color: #334155;">
          <div><strong>姓名：</strong>${resume.name}</div>
          <div><strong>职位：</strong>${resume.title}</div>
          <div><strong>公司：</strong>${resume.company}</div>
        </div>
      </div>

      <div class="status-card">
        <div class="status-title">📈 匹配详情</div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; font-size: 12px;">
          <div style="background: #f1f5f9; padding: 6px; border-radius: 4px;">
            <div style="color: #0369a1;">汽车领域</div>
            <div style="font-weight: 600;">${analysis.automotiveMatch}项</div>
          </div>
          <div style="background: #f1f5f9; padding: 6px; border-radius: 4px;">
            <div style="color: #d97706;">消费电子</div>
            <div style="font-weight: 600;">${analysis.consumerElectronicsMatch}项</div>
          </div>
          <div style="background: #f1f5f9; padding: 6px; border-radius: 4px;">
            <div style="color: #16a34a;">技术技能</div>
            <div style="font-weight: 600;">${analysis.skillMatch}项</div>
          </div>
          <div style="background: #f1f5f9; padding: 6px; border-radius: 4px;">
            <div style="color: #be185d;">管理经验</div>
            <div style="font-weight: 600;">${analysis.experienceMatch}项</div>
          </div>
        </div>
      </div>

      <div class="status-card">
        <div class="status-title">🏷️ 识别关键词</div>
        <div class="keywords-section">
          ${analysis.matchedKeywords.slice(0, 8).map(item => this.getKeywordTag(item)).join('')}
          ${analysis.matchedKeywords.length > 8 ? `<span class="keyword-tag" style="background: #f1f5f9; color: #64748b;">+${analysis.matchedKeywords.length - 8}</span>` : ''}
        </div>
      </div>

      <div class="status-card">
        <div class="status-title">💡 建议</div>
        <ul style="margin: 0; padding-left: 16px; font-size: 12px; color: #475569;">
          ${analysis.suggestions.length > 0 ? analysis.suggestions.map(s => `<li>${s}</li>`).join('') : '<li>暂无特殊建议</li>'}
        </ul>
      </div>

      <button class="btn btn-primary" onclick="window.popupManager.exportReport()">导出分析报告</button>
      <button class="btn btn-secondary" onclick="window.popupManager.refreshAnalysis()">重新分析</button>
    `;

    document.getElementById('content').innerHTML = html;
  }

  getScoreColor(score) {
    if (score >= 70) return '#10b981';
    if (score >= 40) return '#f59e0b';
    return '#ef4444';
  }

  getKeywordTag(item) {
    let className = '';
    switch (item.type) {
      case '消费电子': className = 'ce'; break;
      case '技能': className = 'skill'; break;
      case '经验': className = 'exp'; break;
    }
    return `<span class="keyword-tag ${className}">${item.keyword}</span>`;
  }

  showNoData() {
    const html = `
      <div class="no-data">
        <div class="no-data-icon">📄</div>
        <div>请在简历页面使用</div>
        <div style="font-size: 11px; margin-top: 4px;">支持猎聘、BOSS直聘、智联招聘等平台</div>
      </div>
    `;
    document.getElementById('content').innerHTML = html;
  }

  async exportReport() {
    if (!this.analysisData) return;

    const data = {
      timestamp: new Date().toISOString(),
      url: window.location.href,
      resume: this.analysisData.resume,
      analysis: this.analysisData.analysis
    };

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `简历分析报告_${this.analysisData.resume.name}_${Date.now()}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  async refreshAnalysis() {
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      await chrome.tabs.sendMessage(tab.id, { action: 'refresh' });
      await this.requestAnalysis();
    } catch (error) {
      console.error('Refresh failed:', error);
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.popupManager = new PopupManager();
});