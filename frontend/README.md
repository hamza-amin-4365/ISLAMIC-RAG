# Islamic API Frontend

A minimal web frontend interface for the Islamic RAG API that allows users to query the API and display results in a clean, user-friendly format.

## Features

- Clean, responsive web interface
- Query input form with validation
- Real-time API communication
- Formatted response display
- Error handling and user feedback
- Mobile-friendly design
- Loading states and visual feedback

## Setup and Usage

### Prerequisites

- The Islamic RAG API must be running on `http://localhost:8000`
- A modern web browser with JavaScript enabled

### Running the Frontend

1. **Simple HTTP Server (Recommended)**
   ```bash
   # Using Python 3
   cd frontend
   python -m http.server 8080 --bind 127.0.0.1
   
   # Using Python 2
   python -m SimpleHTTPServer 8080
   
   # Using Node.js (if you have it installed)
   npx http-server . -p 8080
   ```

2. **Direct File Access**
   - Simply open `index.html` in your web browser
   - Note: Some browsers may restrict API calls when opening files directly

3. **Access the Application**
   - Open your browser and navigate to `http://localhost:8080`
   - Or open `index.html` directly in your browser

### Using the Interface

1. **Enter a Query**: Type your question about Islamic topics in the text area
2. **Submit**: Click the "Submit Query" button or press Enter
3. **View Results**: The answer will appear below with expandable sources
4. **Error Handling**: Any errors will be displayed with helpful messages

## File Structure

```
frontend/
├── index.html          # Main HTML structure and layout
├── styles.css          # CSS styling and responsive design
├── script.js           # JavaScript functionality and API communication
└── README.md           # This documentation file
```

## API Integration

The frontend communicates with the Islamic RAG API using the following endpoints:

- **POST /query**: Submit questions and receive answers
  ```json
  {
    "question": "Your question here",
    "top_k": 5
  }
  ```

- **GET /health**: Check API health status (optional)

## Browser Compatibility

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Responsive Design

The interface is designed to work on:
- Desktop computers (1024px+)
- Tablets (768px - 1023px)
- Mobile phones (320px - 767px)

## Troubleshooting

### Common Issues

1. **"Unable to connect to the API"**
   - Ensure the Islamic RAG API is running on `http://localhost:8000`
   - Check that CORS is properly configured in the API

2. **"API endpoint not found"**
   - Verify the API server is running correctly
   - Check that the `/query` endpoint is available

3. **Network errors**
   - Check your internet connection
   - Ensure no firewall is blocking the connection

### Development

To modify the frontend:

1. **HTML Structure**: Edit `index.html` for layout changes
2. **Styling**: Modify `styles.css` for visual changes
3. **Functionality**: Update `script.js` for behavior changes

### API Configuration

The API base URL is configured in `script.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

Change this if your API is running on a different host or port.

## License

This project is part of the Islamic RAG system and follows the same licensing terms.