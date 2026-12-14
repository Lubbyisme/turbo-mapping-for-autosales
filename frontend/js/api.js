// API封装
class API {
    constructor() {
        this.baseURL = localStorage.getItem('api_url') || 'http://localhost:8000';
    }

    setBaseURL(url) {
        this.baseURL = url;
        localStorage.setItem('api_url', url);
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        if (config.body && typeof config.body === 'object') {
            config.body = JSON.stringify(config.body);
        }

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                const error = await response.json().catch(() => ({ detail: '请求失败' }));
                throw new Error(error.detail || `HTTP ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error);
            throw error;
        }
    }

    // 候选人管理
    async getCandidates(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/api/candidates${query ? '?' + query : ''}`);
    }

    async getCandidate(id) {
        return this.request(`/api/candidates/${id}`);
    }

    async createCandidate(data) {
        return this.request('/api/candidates', {
            method: 'POST',
            body: data
        });
    }

    async updateCandidate(id, data) {
        return this.request(`/api/candidates/${id}`, {
            method: 'PUT',
            body: data
        });
    }

    async deleteCandidate(id) {
        return this.request(`/api/candidates/${id}`, {
            method: 'DELETE'
        });
    }

    async getCandidatesStats() {
        return this.request('/api/candidates/stats/count');
    }

    // 搜索
    async search(rules) {
        return this.request('/api/search', {
            method: 'POST',
            body: rules
        });
    }

    async findSimilar(candidateId, limit = 10) {
        return this.request(`/api/search/similar/${candidateId}?limit=${limit}`);
    }

    async getSearchHistory(limit = 20) {
        return this.request(`/api/search/history?limit=${limit}`);
    }

    // Mapping规则
    async getTitles() {
        return this.request('/api/mapping/titles');
    }

    async expandTitle(title, levels = 1) {
        return this.request('/api/mapping/expand', {
            method: 'POST',
            body: { title, levels }
        });
    }

    async getTitleMapping(title) {
        return this.request(`/api/mapping/titles/${encodeURIComponent(title)}`);
    }

    async getRegions() {
        return this.request('/api/mapping/regions');
    }

    async getBrands() {
        return this.request('/api/mapping/brands');
    }

    async getRules() {
        return this.request('/api/mapping/rules');
    }

    async createRule(data) {
        return this.request('/api/mapping/rules', {
            method: 'POST',
            body: data
        });
    }

    async useRule(ruleId) {
        return this.request(`/api/mapping/rules/${ruleId}/use`, {
            method: 'PUT'
        });
    }

    // 文件上传
    async uploadResume(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${this.baseURL}/api/upload/resume`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const err = await response.json().catch(() => ({ detail: '上传失败' }));
            throw new Error(err.detail || '上传失败');
        }

        return response.json();
    }

    async batchUploadResume(files) {
        const formData = new FormData();
        files.forEach(file => formData.append('files', file));

        const response = await fetch(`${this.baseURL}/api/upload/resume/batch`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('批量上传失败');
        }

        return response.json();
    }

    async exportExcel(params = {}) {
        const query = new URLSearchParams(params).toString();
        const response = await fetch(`${this.baseURL}/api/upload/export/excel${query ? '?' + query : ''}`);
        
        if (!response.ok) {
            throw new Error('导出失败');
        }

        return response.blob();
    }

    // 系统
    async healthCheck() {
        try {
            await this.request('/health');
            return true;
        } catch {
            return false;
        }
    }

    // 数据采集
    async startScrape(params) {
        return this.request('/api/scraper/scrape', {
            method: 'POST',
            body: params
        });
    }

    async getScrapeStatus(taskId) {
        return this.request(`/api/scraper/scrape/${taskId}`);
    }

    async stopScrape(taskId) {
        return this.request(`/api/scraper/scrape/${taskId}/stop`, {
            method: 'POST'
        });
    }

    async updateCookie(platform, cookie) {
        return this.request('/api/scraper/cookies', {
            method: 'PUT',
            body: { platform, cookie }
        });
    }

    async getCookie(platform) {
        return this.request(`/api/scraper/cookies/${platform}`);
    }

    async updateScraperConfig(config) {
        return this.request('/api/scraper/config', {
            method: 'PUT',
            body: config
        });
    }

    async getScraperConfig() {
        return this.request('/api/scraper/config');
    }

    async importCandidates(candidates) {
        return this.request('/api/scraper/import', {
            method: 'POST',
            body: candidates
        });
    }
}

const api = new API();
