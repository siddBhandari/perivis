// Crypto Monitor Dashboard JavaScript

class CryptoDashboard {
    constructor() {
        this.socket = null;
        this.autoRefreshInterval = null;
        this.isAutoRefreshEnabled = true;
        this.lastUpdateTime = null;
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.connectWebSocket();
        this.loadInitialData();
        this.startAutoRefresh();
    }
    
    setupEventListeners() {
        // Refresh button
        document.getElementById('refresh-btn').addEventListener('click', () => {
            this.refreshData();
        });
        
        // Auto-refresh toggle
        document.getElementById('auto-refresh').addEventListener('change', (e) => {
            this.isAutoRefreshEnabled = e.target.checked;
            if (this.isAutoRefreshEnabled) {
                this.startAutoRefresh();
            } else {
                this.stopAutoRefresh();
            }
        });
    }
    
    connectWebSocket() {
        // Check if Socket.IO is available
        if (typeof io === 'undefined') {
            console.log('WebSocket not available, using polling mode');
            this.updateConnectionStatus('Polling Mode', 'info');
            return;
        }
        
        try {
            this.socket = io();
            
            this.socket.on('connect', () => {
                console.log('Connected to WebSocket');
                this.updateConnectionStatus('Connected', 'success');
            });
            
            this.socket.on('disconnect', () => {
                console.log('Disconnected from WebSocket');
                this.updateConnectionStatus('Disconnected', 'error');
            });
            
            this.socket.on('price_update', (data) => {
                this.updatePrices(data.prices);
                this.updateLastUpdateTime(data.timestamp);
                
                // Check for new alerts
                if (data.alerts && data.alerts.length > 0) {
                    this.showNewAlerts(data.alerts);
                }
            });
            
            this.socket.on('error', (data) => {
                console.error('WebSocket error:', data.message);
                this.showAlert('WebSocket Error: ' + data.message, 'error');
            });
        } catch (error) {
            console.log('WebSocket connection failed, using polling mode:', error);
            this.updateConnectionStatus('Polling Mode', 'info');
            this.socket = null;
        }
    }
    
    async loadInitialData() {
        try {
            await Promise.all([
                this.loadPrices(),
                this.loadAlerts(),
                this.loadMarketSentiment()
            ]);
        } catch (error) {
            console.error('Error loading initial data:', error);
            this.showAlert('Error loading data: ' + error.message, 'error');
        }
    }
    
    async loadPrices() {
        try {
            const response = await fetch('/api/latest-prices');
            const data = await response.json();
            
            if (data.success) {
                this.updatePrices(data.data);
                this.updateLastUpdateTime(data.timestamp);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error loading prices:', error);
            this.showTableError('Error loading prices: ' + error.message);
        }
    }
    
    async loadAlerts() {
        try {
            const response = await fetch('/api/alerts?hours=24');
            const data = await response.json();
            
            if (data.success) {
                this.updateAlerts(data.data);
                this.updateAlertCount(data.count);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error loading alerts:', error);
            this.showAlertsError('Error loading alerts: ' + error.message);
        }
    }
    
    async loadMarketSentiment() {
        try {
            const response = await fetch('/api/market-sentiment');
            const data = await response.json();
            
            if (data.success) {
                this.updateMarketSentiment(data.data);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error loading market sentiment:', error);
        }
    }
    
    updatePrices(prices) {
        const tbody = document.getElementById('prices-table-body');
        
        if (!prices || prices.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="loading">No price data available</td></tr>';
            return;
        }
        
        // Sort by market cap (descending)
        prices.sort((a, b) => (b.market_cap || 0) - (a.market_cap || 0));
        
        tbody.innerHTML = prices.map(crypto => {
            const changeClass = this.getChangeClass(crypto.price_change_percentage_24h);
            const changeText = this.formatChange(crypto.price_change_percentage_24h);
            const volume = this.formatNumber(crypto.volume_24h);
            const marketCap = this.formatNumber(crypto.market_cap);
            
            return `
                <tr class="fade-in">
                    <td><strong>${crypto.symbol}</strong></td>
                    <td>${crypto.name}</td>
                    <td>$${this.formatPrice(crypto.price)}</td>
                    <td><span class="price-change ${changeClass}">${changeText}</span></td>
                    <td>$${volume}</td>
                    <td>$${marketCap}</td>
                    <td>
                        <span class="alert-indicator ${this.getAlertLevel(crypto)}"></span>
                        ${this.getStatusText(crypto)}
                    </td>
                </tr>
            `;
        }).join('');
        
        this.updateMarketOverview(prices);
    }
    
    updateAlerts(alerts) {
        const container = document.getElementById('alerts-container');
        
        if (!alerts || alerts.length === 0) {
            container.innerHTML = '<div class="loading">No recent alerts</div>';
            return;
        }
        
        // Sort by creation time (newest first)
        alerts.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
        
        container.innerHTML = alerts.slice(0, 10).map(alert => {
            const timeAgo = this.getTimeAgo(alert.created_at);
            const changeText = alert.change_percentage ? 
                `${alert.change_percentage > 0 ? '+' : ''}${alert.change_percentage.toFixed(2)}%` : 
                (alert.volume_change_percentage ? 
                    `${alert.volume_change_percentage > 0 ? '+' : ''}${alert.volume_change_percentage.toFixed(2)}% vol` : 
                    '');
            
            return `
                <div class="alert-item ${alert.severity} fade-in">
                    <div class="alert-header">
                        <span class="alert-symbol">${alert.symbol}</span>
                        <span class="alert-time">${timeAgo}</span>
                    </div>
                    <div class="alert-message">${alert.message}</div>
                    <div class="alert-details">
                        <span><strong>Type:</strong> ${alert.alert_type.replace('_', ' ')}</span>
                        <span><strong>Severity:</strong> ${alert.severity}</span>
                        ${changeText ? `<span><strong>Change:</strong> ${changeText}</span>` : ''}
                    </div>
                </div>
            `;
        }).join('');
    }
    
    updateMarketSentiment(sentiment) {
        const sentimentElement = document.getElementById('market-sentiment');
        sentimentElement.textContent = sentiment.sentiment.toUpperCase();
        sentimentElement.className = `sentiment-${sentiment.sentiment}`;
    }
    
    updateMarketOverview(prices) {
        let gaining = 0, losing = 0, neutral = 0;
        
        prices.forEach(crypto => {
            const change = crypto.price_change_percentage_24h;
            if (change > 1) gaining++;
            else if (change < -1) losing++;
            else neutral++;
        });
        
        document.getElementById('gaining-count').textContent = gaining;
        document.getElementById('losing-count').textContent = losing;
        document.getElementById('neutral-count').textContent = neutral;
    }
    
    updateAlertCount(count) {
        document.getElementById('alert-count').textContent = count;
    }
    
    updateLastUpdateTime(timestamp) {
        const lastUpdateElement = document.getElementById('last-update');
        const date = new Date(timestamp);
        lastUpdateElement.textContent = date.toLocaleTimeString();
        this.lastUpdateTime = date;
    }
    
    showNewAlerts(alerts) {
        alerts.forEach(alert => {
            if (alert.severity === 'critical' || alert.severity === 'high') {
                this.showAlert(`${alert.symbol}: ${alert.message}`, 'warning');
            }
        });
    }
    
    showAlert(message, type = 'info') {
        const banner = document.getElementById('alert-banner');
        const messageElement = document.getElementById('alert-message');
        
        messageElement.textContent = message;
        banner.className = `alert-banner alert-${type}`;
        banner.classList.remove('hidden');
        
        // Auto-hide after 10 seconds
        setTimeout(() => {
            this.hideAlertBanner();
        }, 10000);
    }
    
    hideAlertBanner() {
        document.getElementById('alert-banner').classList.add('hidden');
    }
    
    refreshData() {
        this.loadInitialData();
        
        // Request real-time update via WebSocket (if available)
        if (this.socket && this.socket.connected) {
            this.socket.emit('request_update');
        }
    }
    
    startAutoRefresh() {
        if (this.autoRefreshInterval) {
            clearInterval(this.autoRefreshInterval);
        }
        
        if (this.isAutoRefreshEnabled) {
            this.autoRefreshInterval = setInterval(() => {
                this.refreshData();
            }, 30000); // 30 seconds
        }
    }
    
    stopAutoRefresh() {
        if (this.autoRefreshInterval) {
            clearInterval(this.autoRefreshInterval);
            this.autoRefreshInterval = null;
        }
    }
    
    // Utility functions
    formatPrice(price) {
        if (price >= 1) {
            return price.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        } else {
            return price.toFixed(6);
        }
    }
    
    formatChange(change) {
        const sign = change >= 0 ? '+' : '';
        return `${sign}${change.toFixed(2)}%`;
    }
    
    formatNumber(num) {
        if (num >= 1e12) return (num / 1e12).toFixed(1) + 'T';
        if (num >= 1e9) return (num / 1e9).toFixed(1) + 'B';
        if (num >= 1e6) return (num / 1e6).toFixed(1) + 'M';
        if (num >= 1e3) return (num / 1e3).toFixed(1) + 'K';
        return num.toFixed(0);
    }
    
    getChangeClass(change) {
        if (change > 1) return 'positive';
        if (change < -1) return 'negative';
        return 'neutral';
    }
    
    getAlertLevel(crypto) {
        // This would be determined by recent alerts for this crypto
        // For now, return a default level
        return 'low';
    }
    
    getStatusText(crypto) {
        const change = crypto.price_change_percentage_24h;
        if (change > 5) return 'Hot';
        if (change < -5) return 'Cold';
        return 'Normal';
    }
    
    getTimeAgo(timestamp) {
        const now = new Date();
        const time = new Date(timestamp);
        const diffMs = now - time;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMins / 60);
        const diffDays = Math.floor(diffHours / 24);
        
        if (diffMins < 1) return 'Just now';
        if (diffMins < 60) return `${diffMins}m ago`;
        if (diffHours < 24) return `${diffHours}h ago`;
        return `${diffDays}d ago`;
    }
    
    showTableError(message) {
        const tbody = document.getElementById('prices-table-body');
        tbody.innerHTML = `<tr><td colspan="7" class="loading" style="color: #e74c3c;">${message}</td></tr>`;
    }
    
    showAlertsError(message) {
        const container = document.getElementById('alerts-container');
        container.innerHTML = `<div class="loading" style="color: #e74c3c;">${message}</div>`;
    }
    
    updateConnectionStatus(status, type) {
        // You could add a connection status indicator here
        console.log(`Connection status: ${status} (${type})`);
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new CryptoDashboard();
});

// Global function for alert banner close button
function hideAlertBanner() {
    document.getElementById('alert-banner').classList.add('hidden');
}
