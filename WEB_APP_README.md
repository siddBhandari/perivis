# 🌐 Crypto Monitor Web Dashboard

A beautiful, real-time web dashboard for monitoring cryptocurrency prices and alerts.

## 🚀 Features

### 📊 **Real-time Dashboard**
- **Live Price Updates**: Real-time cryptocurrency price monitoring
- **Market Overview**: Visual summary of market performance
- **Alert System**: Red-highlighted alerts for anomalies
- **Responsive Design**: Works on desktop, tablet, and mobile

### 🎨 **Beautiful UI**
- **Modern Design**: Clean, professional interface
- **Color-coded Alerts**: Red for critical, yellow for high, etc.
- **Animated Elements**: Smooth transitions and hover effects
- **Dark/Light Theme**: Easy on the eyes

### ⚡ **Real-time Features**
- **WebSocket Integration**: Instant updates without page refresh
- **Auto-refresh**: Configurable automatic data updates
- **Live Alerts**: Immediate notification of price anomalies
- **Market Sentiment**: Real-time market analysis

## 🛠️ **Quick Start**

### 1. **Start the Web Application**
```bash
cd /home/ubuntu/sidd-personal/crypto_monitor
./start_web_app.sh
```

### 2. **Access the Dashboard**
Open your browser and go to:
```
http://localhost:5000
```

### 3. **Start Monitoring with Web Integration**
```bash
# In another terminal
python3 crypto_monitor_with_web.py --verbose
```

## 📱 **Dashboard Sections**

### **Header**
- **Market Sentiment**: Bullish/Bearish/Neutral with confidence
- **Last Update**: Timestamp of latest data
- **Active Alerts**: Count of current alerts

### **Market Overview Cards**
- **Gaining**: Number of cryptocurrencies with positive 24h change
- **Losing**: Number of cryptocurrencies with negative 24h change  
- **Neutral**: Number of cryptocurrencies with minimal change

### **Cryptocurrency Prices Table**
- **Symbol & Name**: Cryptocurrency identifier
- **Price**: Current USD price
- **24h Change**: Percentage change with color coding
- **Volume**: 24-hour trading volume
- **Market Cap**: Total market capitalization
- **Status**: Alert indicators and status

### **Recent Alerts**
- **Alert Type**: Price spike, volume spike, statistical outlier
- **Severity**: Critical (red), High (orange), Medium (yellow), Low (green)
- **Message**: Detailed alert description
- **Timestamp**: When the alert occurred

## 🎯 **Alert System**

### **Alert Types**
- **Price Spike**: Significant price increase
- **Price Drop**: Significant price decrease
- **Volume Spike**: Unusual trading volume
- **Statistical Outlier**: Statistical anomaly detection

### **Severity Levels**
- **🔴 Critical**: >25% price change (Red highlighting)
- **🟠 High**: 15-25% price change (Orange highlighting)
- **🟡 Medium**: 10-15% price change (Yellow highlighting)
- **🟢 Low**: 5-10% price change (Green highlighting)

### **Real-time Alert Notifications**
- **Banner Alerts**: Top banner for critical alerts
- **Table Indicators**: Color-coded status in price table
- **Alert Panel**: Dedicated section for recent alerts

## 🔧 **Configuration**

### **Auto-refresh Settings**
- **Default**: 30 seconds
- **Toggle**: Enable/disable auto-refresh
- **Manual**: Click refresh button for immediate update

### **Alert Thresholds**
Configure in `.env` file:
```env
PRICE_CHANGE_THRESHOLD=10.0    # Percentage for price alerts
VOLUME_CHANGE_THRESHOLD=50.0   # Percentage for volume alerts
```

## 🌐 **API Endpoints**

The web app provides REST API endpoints:

### **Get Latest Prices**
```
GET /api/latest-prices
```

### **Get Recent Alerts**
```
GET /api/alerts?hours=24
```

### **Get Price History**
```
GET /api/price-history/BTC?hours=24
```

### **Get Market Sentiment**
```
GET /api/market-sentiment
```

## 🔄 **Real-time Updates**

### **WebSocket Events**
- **price_update**: New price data
- **alert_notification**: New alerts
- **market_sentiment**: Sentiment changes

### **Integration with Monitoring System**
The enhanced monitoring script (`crypto_monitor_with_web.py`) automatically broadcasts updates to the web dashboard when new data is available.

## 📊 **Data Visualization**

### **Price Changes**
- **Green**: Positive change (>1%)
- **Red**: Negative change (<-1%)
- **Gray**: Neutral change (-1% to 1%)

### **Alert Indicators**
- **Pulsing Red Dot**: Critical alerts
- **Solid Colored Dots**: Other severity levels
- **Status Text**: Hot/Cold/Normal based on performance

### **Market Sentiment**
- **Bullish**: Green background, upward trend
- **Bearish**: Red background, downward trend
- **Neutral**: Gray background, stable market

## 🚨 **Alert Examples**

### **Critical Alert (Red)**
```
🚨 CRITICAL ALERT - BTC: Significant price increase of 92.15% detected
```

### **Volume Alert**
```
📊 VOLUME ALERT - ETH: Significant volume increase of 70.17% detected
```

### **Statistical Outlier**
```
📈 STATISTICAL ALERT - BNB: Statistical outlier detected: Z-score of 4.2
```

## 🎨 **UI Features**

### **Responsive Design**
- **Desktop**: Full table view with all columns
- **Tablet**: Optimized layout with essential data
- **Mobile**: Stacked cards for easy reading

### **Interactive Elements**
- **Hover Effects**: Smooth animations on table rows
- **Click Actions**: Expandable alert details
- **Auto-hide Banners**: Alert banners auto-dismiss after 10 seconds

### **Visual Feedback**
- **Loading States**: Spinner animations during data fetch
- **Error Handling**: Clear error messages
- **Connection Status**: WebSocket connection indicators

## 🔧 **Troubleshooting**

### **Web App Not Loading**
1. Check if Flask is running: `ps aux | grep web_app.py`
2. Verify port 5000 is available: `netstat -tlnp | grep 5000`
3. Check database connection: `python3 -c "from database.operations import CryptoDatabaseOperations; print('DB OK')"`

### **No Real-time Updates**
1. Ensure WebSocket connection is established
2. Check browser console for JavaScript errors
3. Verify monitoring script is running with web integration

### **Missing Data**
1. Run monitoring cycle: `python3 crypto_monitor.py --verbose`
2. Check database: `python3 explore_data.py`
3. Verify API key is configured (for real data)

## 🚀 **Advanced Usage**

### **Custom Alert Thresholds**
Modify the anomaly detector thresholds in `services/anomaly_detector.py`:
```python
self.price_threshold = 15.0  # 15% instead of 10%
self.volume_threshold = 75.0  # 75% instead of 50%
```

### **Adding New Cryptocurrencies**
Update the list in `config.py`:
```python
CRYPTOCURRENCIES = [
    'BTC', 'ETH', 'BNB', 'XRP', 'ADA', 'SOL',
    'YOUR_NEW_COIN'  # Add here
]
```

### **Custom Styling**
Modify `static/css/dashboard.css` to customize:
- Colors and themes
- Layout and spacing
- Animations and transitions

## 📈 **Performance**

### **Optimizations**
- **Efficient Queries**: Optimized database queries with indexes
- **Caching**: Browser caching for static assets
- **Compression**: Gzipped responses for faster loading
- **Lazy Loading**: Load data as needed

### **Scalability**
- **Database Indexing**: Optimized for time-series data
- **Connection Pooling**: Efficient database connections
- **WebSocket Scaling**: Ready for multiple clients

## 🔒 **Security**

### **Best Practices**
- **Input Validation**: All API inputs are validated
- **SQL Injection Protection**: Parameterized queries
- **XSS Prevention**: Escaped output in templates
- **CSRF Protection**: Flask-WTF integration ready

## 🎯 **Future Enhancements**

### **Planned Features**
- **Portfolio Tracking**: Personal portfolio monitoring
- **Technical Indicators**: RSI, MACD, Bollinger Bands
- **Email Notifications**: Alert delivery via email
- **Mobile App**: Native mobile application
- **Advanced Charts**: Interactive price charts
- **Social Sentiment**: Twitter/Reddit sentiment analysis

## 📞 **Support**

For issues or questions:
1. Check the logs in `logs/` directory
2. Review the main README.md
3. Test individual components
4. Check database connectivity

---

**🎉 Enjoy your real-time cryptocurrency monitoring dashboard!**

