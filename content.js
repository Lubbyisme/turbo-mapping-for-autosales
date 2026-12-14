class ResumeAnalyzer {
  constructor() {
    this.keywords = {
      automotive: ['汽车', '整车', '新能源', 'EV', '动力电池', '自动驾驶', 'ADAS', '智能座舱', '车联网', 'OTA', '底盘', '动力总成', '电控', 'BMS', 'MCU', '域控制器', '汽车销售', '4S店', '汽车营销'],
      consumerElectronics: ['消费电子', '智能手机', 'IoT', '智能家居', '智能穿戴', 'VR/AR', '芯片', '半导体', 'PCB', '传感器', '摄像头', '显示屏', '电池管理', '电子产品销售'],
      marketing: ['市场营销', '品牌推广', '数字营销', '内容营销', '社交媒体', '新媒体', 'SEO', 'SEM', '广告投放', '品牌策划', '活动策划', '市场调研', '用户增长', '转化率', 'ROI', 'KPI', '营销策略'],
      sales: ['销售', '业务拓展', 'BD', '客户开发', '渠道管理', '大客户', 'KA', '销售管理', '销售总监', '区域销售', '销售代表', '业绩达成', '销售目标', '客户关系', 'CRM', '销售团队', '销售流程'],
      skills: ['C++', 'Python', 'Java', '嵌入式', 'Linux', 'RTOS', 'CAN总线', '以太网', 'TCP/IP', '通信协议', '算法', '深度学习', '计算机视觉', '图像处理', '数据分析', 'Excel', 'PPT', '商务谈判', '客户管理'],
      experience: ['项目管理', '团队管理', '架构设计', '技术攻关', '成本控制', '质量体系', 'ISO', 'IATF16949', '量产', '研发流程', '销售管理', '渠道管理', '客户管理', '预算管理', '绩效考核']
    };
    
    this.resumeData = {};
    this.analysisResult = {};
    this.riskPoints = [];
    this.jdMapping = [];
    
    this.init();
  }

  init() {
    this.extractResumeData();
    this.analyzeResume();
    this.injectUI();
    this.setupMessageListener();
  }

  extractResumeData() {
    const resume = {
      name: this.extractName(),
      title: this.extractTitle(),
      company: this.extractCompany(),
      experience: this.extractExperience(),
      education: this.extractEducation(),
      skills: this.extractSkills(),
      projects: this.extractProjects(),
      contact: this.extractContact(),
      fullText: this.extractFullText()
    };
    
    this.resumeData = resume;
    return resume;
  }

  extractName() {
    const selectors = ['.name', '.user-name', '.resume-name', '.candidate-name', 'h1', '.profile-name'];
    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (element && element.textContent.trim()) {
        const text = element.textContent.trim();
        if (text.length < 10 && !text.includes('简历') && !text.includes('职位')) {
          return text;
        }
      }
    }
    return '未识别';
  }

  extractTitle() {
    const selectors = ['.title', '.job-title', '.position', '.candidate-title', '.resume-title'];
    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (element && element.textContent.trim()) {
        return element.textContent.trim();
      }
    }
    return '未识别';
  }

  extractCompany() {
    const selectors = ['.company', '.work-company', '.experience-company', '.company-name'];
    const companies = [];
    for (const selector of selectors) {
      const elements = document.querySelectorAll(selector);
      elements.forEach(el => {
        const text = el.textContent.trim();
        if (text && !companies.includes(text)) {
          companies.push(text);
        }
      });
    }
    return companies.length > 0 ? companies.join('; ') : '未识别';
  }

  extractExperience() {
    const selectors = ['.experience', '.work-experience', '.timeline', '.career'];
    let experience = '';
    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (element) {
        experience += element.textContent.trim() + ' ';
      }
    }
    return experience || '未识别';
  }

  extractEducation() {
    const selectors = ['.education', '.edu', '.school'];
    let education = '';
    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (element) {
        education += element.textContent.trim() + ' ';
      }
    }
    return education || '未识别';
  }

  extractSkills() {
    const selectors = ['.skills', '.skill', '.tags', '.tag'];
    const skills = [];
    for (const selector of selectors) {
      const elements = document.querySelectorAll(selector);
      elements.forEach(el => {
        const text = el.textContent.trim();
        if (text && !skills.includes(text)) {
          skills.push(text);
        }
      });
    }
    return skills.length > 0 ? skills.join('; ') : '未识别';
  }

  extractProjects() {
    const selectors = ['.projects', '.project', '.project-experience'];
    let projects = '';
    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (element) {
        projects += element.textContent.trim() + ' ';
      }
    }
    return projects || '未识别';
  }

  extractContact() {
    const selectors = ['.contact', '.phone', '.email', '.mobile'];
    const contacts = [];
    for (const selector of selectors) {
      const elements = document.querySelectorAll(selector);
      elements.forEach(el => {
        const text = el.textContent.trim();
        if (text && !contacts.includes(text)) {
          contacts.push(text);
        }
      });
    }
    return contacts.length > 0 ? contacts.join('; ') : '未识别';
  }

  extractFullText() {
    const bodyText = document.body.innerText || '';
    return bodyText.substring(0, 5000);
  }

  analyzeResume() {
    const fullText = this.resumeData.fullText.toLowerCase();
    const result = {
      score: 0,
      automotiveMatch: 0,
      consumerElectronicsMatch: 0,
      skillMatch: 0,
      experienceMatch: 0,
      matchedKeywords: [],
      suggestions: [],
      summary: ''
    };

    this.keywords.automotive.forEach(keyword => {
      if (fullText.includes(keyword.toLowerCase())) {
        result.automotiveMatch++;
        result.matchedKeywords.push({ type: '汽车领域', keyword });
      }
    });

    this.keywords.consumerElectronics.forEach(keyword => {
      if (fullText.includes(keyword.toLowerCase())) {
        result.consumerElectronicsMatch++;
        result.matchedKeywords.push({ type: '消费电子', keyword });
      }
    });

    this.keywords.skills.forEach(keyword => {
      if (fullText.includes(keyword.toLowerCase())) {
        result.skillMatch++;
        result.matchedKeywords.push({ type: '技能', keyword });
      }
    });

    this.keywords.experience.forEach(keyword => {
      if (fullText.includes(keyword.toLowerCase())) {
        result.experienceMatch++;
        result.matchedKeywords.push({ type: '经验', keyword });
      }
    });

    const totalKeywords = this.keywords.automotive.length + this.keywords.consumerElectronics.length;
    const domainScore = ((result.automotiveMatch + result.consumerElectronicsMatch) / totalKeywords) * 50;
    const skillScore = (result.skillMatch / this.keywords.skills.length) * 30;
    const expScore = (result.experienceMatch / this.keywords.experience.length) * 20;
    
    result.score = Math.round(domainScore + skillScore + expScore);

    result.summary = this.generateSummary(result);
    result.suggestions = this.generateSuggestions(result);

    this.analysisResult = result;
    return result;
  }

  generateSummary(result) {
    const summaries = [];
    
    if (result.automotiveMatch >= 5) {
      summaries.push('汽车领域经验丰富');
    } else if (result.automotiveMatch >= 2) {
      summaries.push('具备汽车领域背景');
    }
    
    if (result.consumerElectronicsMatch >= 5) {
      summaries.push('消费电子领域经验丰富');
    } else if (result.consumerElectronicsMatch >= 2) {
      summaries.push('具备消费电子背景');
    }
    
    if (result.skillMatch >= 5) {
      summaries.push('技术技能全面');
    } else if (result.skillMatch >= 2) {
      summaries.push('具备一定技术能力');
    }
    
    if (result.experienceMatch >= 3) {
      summaries.push('管理经验丰富');
    }
    
    return summaries.length > 0 ? summaries.join('；') : '综合评估中';
  }

  generateSuggestions(result) {
    const suggestions = [];
    
    if (result.automotiveMatch === 0 && result.consumerElectronicsMatch === 0) {
      suggestions.push('未发现明显的汽车或消费电子领域经验');
    }
    
    if (result.skillMatch === 0) {
      suggestions.push('技术技能描述较少，建议进一步了解');
    }
    
    if (result.score < 30) {
      suggestions.push('整体匹配度较低，建议重点关注其他候选人');
    } else if (result.score >= 70) {
      suggestions.push('匹配度较高，建议优先联系');
    }
    
    return suggestions;
  }

  injectUI() {
    if (document.querySelector('#rms-analyzer-panel')) {
      document.querySelector('#rms-analyzer-panel').remove();
    }

    const panel = document.createElement('div');
    panel.id = 'rms-analyzer-panel';
    panel.innerHTML = this.generatePanelHTML();
    document.body.appendChild(panel);

    this.addPanelStyles();
  }

  generatePanelHTML() {
    const result = this.analysisResult;
    const scoreColor = result.score >= 70 ? '#10b981' : result.score >= 40 ? '#f59e0b' : '#ef4444';
    
    return `
      <div class="rms-header">
        <div class="rms-title">
          <span class="rms-icon">🎯</span>
          <span>简历RMS专家</span>
        </div>
        <button class="rms-close" onclick="document.getElementById('rms-analyzer-panel').style.display='none'">×</button>
      </div>
      
      <div class="rms-content">
        <div class="rms-score-section">
          <div class="rms-score-circle" style="background: conic-gradient(${scoreColor} ${result.score * 3.6}deg, #e5e7eb ${result.score * 3.6}deg)">
            <div class="rms-score-inner">
              <span class="rms-score-value">${result.score}</span>
              <span class="rms-score-label">分</span>
            </div>
          </div>
          <div class="rms-score-info">
            <div class="rms-summary">${result.summary}</div>
          </div>
        </div>

        <div class="rms-section">
          <h3>🔍 匹配详情</h3>
          <div class="rms-metrics">
            <div class="rms-metric">
              <span class="rms-metric-label">汽车领域</span>
              <span class="rms-metric-value">${result.automotiveMatch}项</span>
            </div>
            <div class="rms-metric">
              <span class="rms-metric-label">消费电子</span>
              <span class="rms-metric-value">${result.consumerElectronicsMatch}项</span>
            </div>
            <div class="rms-metric">
              <span class="rms-metric-label">技术技能</span>
              <span class="rms-metric-value">${result.skillMatch}项</span>
            </div>
            <div class="rms-metric">
              <span class="rms-metric-label">管理经验</span>
              <span class="rms-metric-value">${result.experienceMatch}项</span>
            </div>
          </div>
        </div>

        <div class="rms-section">
          <h3>🏷️ 识别关键词</h3>
          <div class="rms-keywords">
            ${result.matchedKeywords.slice(0, 10).map(item => 
              `<span class="rms-keyword" data-type="${item.type}">${item.keyword}</span>`
            ).join('')}
            ${result.matchedKeywords.length > 10 ? `<span class="rms-keyword-more">+${result.matchedKeywords.length - 10}项</span>` : ''}
          </div>
        </div>

        <div class="rms-section">
          <h3>💡 建议</h3>
          <ul class="rms-suggestions">
            ${result.suggestions.length > 0 ? result.suggestions.map(s => `<li>${s}</li>`).join('') : '<li>暂无特殊建议</li>'}
          </ul>
        </div>

        <div class="rms-section">
          <h3>📋 简历信息</h3>
          <div class="rms-resume-info">
            <div><strong>姓名：</strong>${this.resumeData.name}</div>
            <div><strong>职位：</strong>${this.resumeData.title}</div>
            <div><strong>公司：</strong>${this.resumeData.company}</div>
          </div>
        </div>
      </div>

      <div class="rms-footer">
        <button class="rms-btn rms-btn-primary" onclick="window.rmsAnalyzer.exportResult()">导出报告</button>
        <button class="rms-btn rms-btn-secondary" onclick="window.rmsAnalyzer.refreshAnalysis()">重新分析</button>
      </div>
    `;
  }

  addPanelStyles() {
    const style = document.createElement('style');
    style.textContent = `
      #rms-analyzer-panel {
        position: fixed;
        right: 20px;
        top: 20px;
        width: 360px;
        background: white;
        border-radius: 12px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.15);
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        z-index: 99999;
        overflow: hidden;
        animation: slideIn 0.3s ease-out;
      }

      @keyframes slideIn {
        from {
          transform: translateX(100%);
          opacity: 0;
        }
        to {
          transform: translateX(0);
          opacity: 1;
        }
      }

      .rms-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
      }

      .rms-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 600;
        font-size: 14px;
      }

      .rms-icon {
        font-size: 18px;
      }

      .rms-close {
        background: rgba(255,255,255,0.2);
        border: none;
        color: white;
        width: 28px;
        height: 28px;
        border-radius: 50%;
        font-size: 18px;
        cursor: pointer;
        transition: background 0.2s;
      }

      .rms-close:hover {
        background: rgba(255,255,255,0.3);
      }

      .rms-content {
        padding: 16px 20px;
        max-height: 450px;
        overflow-y: auto;
      }

      .rms-score-section {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 20px;
        padding-bottom: 16px;
        border-bottom: 1px solid #e5e7eb;
      }

      .rms-score-circle {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
      }

      .rms-score-inner {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: white;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
      }

      .rms-score-value {
        font-size: 24px;
        font-weight: 700;
        line-height: 1;
      }

      .rms-score-label {
        font-size: 10px;
        color: #6b7280;
      }

      .rms-summary {
        font-size: 13px;
        color: #374151;
        line-height: 1.5;
      }

      .rms-section {
        margin-bottom: 16px;
      }

      .rms-section h3 {
        font-size: 13px;
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 10px;
      }

      .rms-metrics {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
      }

      .rms-metric {
        display: flex;
        justify-content: space-between;
        padding: 8px 10px;
        background: #f9fafb;
        border-radius: 6px;
        font-size: 12px;
      }

      .rms-metric-label {
        color: #6b7280;
      }

      .rms-metric-value {
        font-weight: 600;
        color: #374151;
      }

      .rms-keywords {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
      }

      .rms-keyword {
        padding: 4px 10px;
        background: #e0f2fe;
        color: #0369a1;
        border-radius: 12px;
        font-size: 11px;
      }

      .rms-keyword[data-type="消费电子"] {
        background: #fef3c7;
        color: #d97706;
      }

      .rms-keyword[data-type="技能"] {
        background: #dcfce7;
        color: #16a34a;
      }

      .rms-keyword[data-type="经验"] {
        background: #fce7f3;
        color: #be185d;
      }

      .rms-keyword-more {
        padding: 4px 10px;
        background: #f3f4f6;
        color: #6b7280;
        border-radius: 12px;
        font-size: 11px;
      }

      .rms-suggestions {
        margin: 0;
        padding-left: 20px;
        font-size: 12px;
        color: #4b5563;
        line-height: 1.6;
      }

      .rms-resume-info {
        font-size: 12px;
        color: #374151;
        line-height: 1.8;
      }

      .rms-footer {
        display: flex;
        gap: 8px;
        padding: 12px 20px;
        border-top: 1px solid #e5e7eb;
        background: #f9fafb;
      }

      .rms-btn {
        flex: 1;
        padding: 10px;
        border: none;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 500;
        cursor: pointer;
        transition: all 0.2s;
      }

      .rms-btn-primary {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
      }

      .rms-btn-primary:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 8px rgba(102,126,234,0.3);
      }

      .rms-btn-secondary {
        background: white;
        color: #6b7280;
        border: 1px solid #d1d5db;
      }

      .rms-btn-secondary:hover {
        background: #f3f4f6;
      }
    `;
    document.head.appendChild(style);
  }

  exportResult() {
    const data = {
      timestamp: new Date().toISOString(),
      url: window.location.href,
      resume: this.resumeData,
      analysis: this.analysisResult
    };

    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `简历分析报告_${this.resumeData.name}_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  refreshAnalysis() {
    this.extractResumeData();
    this.analyzeResume();
    this.injectUI();
  }

  setupMessageListener() {
    chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
      if (request.action === 'getAnalysis') {
        sendResponse({
          resume: this.resumeData,
          analysis: this.analysisResult
        });
      } else if (request.action === 'refresh') {
        this.refreshAnalysis();
        sendResponse({ status: 'done' });
      }
    });
  }

  getResult() {
    return {
      resume: this.resumeData,
      analysis: this.analysisResult
    };
  }
}

document.addEventListener('DOMContentLoaded', () => {
  setTimeout(() => {
    window.rmsAnalyzer = new ResumeAnalyzer();
  }, 1000);
});

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    setTimeout(() => {
      window.rmsAnalyzer = new ResumeAnalyzer();
    }, 1000);
  });
} else {
  setTimeout(() => {
    window.rmsAnalyzer = new ResumeAnalyzer();
  }, 1000);
}