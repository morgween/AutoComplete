# React Sentence Autocomplete Component

A production-ready React component that provides intelligent sentence autocomplete functionality. Can be easily integrated into any website.

## Quick Start

### 1. Start the Backend API

```bash
# Install Flask and Flask-CORS
pip install flask flask-cors

# Start the API server
python react-component/api_server.py --data ./Data
```

The API will be available at `http://localhost:5000`

### 2. Use the React Component

#### Option A: In a React Project

```jsx
import SentenceAutocomplete from "./react-component/SentenceAutocomplete";
import "./react-component/SentenceAutocomplete.css";

function App() {
  const handleSelect = (suggestion) => {
    console.log("Selected:", suggestion);
  };

  return (
    <div className="App">
      <h1>My Application</h1>
      <SentenceAutocomplete
        apiEndpoint="http://localhost:5000/autocomplete"
        placeholder="Start typing..."
        minChars={2}
        maxSuggestions={5}
        onSelect={handleSelect}
      />
    </div>
  );
}
```

#### Option B: Standalone HTML (No Build Required)

Open `example.html` in your browser for a working demo:

```bash
# Make sure API is running first
python react-component/api_server.py --data ./Data

# Open in browser
open react-component/example.html
```

## Component Props

| Prop             | Type     | Default                                | Description                                   |
| ---------------- | -------- | -------------------------------------- | --------------------------------------------- |
| `apiEndpoint`    | string   | `'http://localhost:5000/autocomplete'` | Backend API URL                               |
| `placeholder`    | string   | `'Start typing...'`                    | Input placeholder text                        |
| `minChars`       | number   | `2`                                    | Minimum characters before showing suggestions |
| `maxSuggestions` | number   | `5`                                    | Maximum number of suggestions to display      |
| `onSelect`       | function | `null`                                 | Callback when a suggestion is selected        |
| `className`      | string   | `''`                                   | Additional CSS class names                    |

## API Server

### Starting the Server

```bash
python react-component/api_server.py --data ./Data --port 5000
```

### Available Options

- `--data`: Path to data directory (required)
- `--port`: Port number (default: 5000)
- `--host`: Host to bind to (default: 0.0.0.0)
- `--debug`: Enable debug mode

### API Endpoints

#### `GET /autocomplete`

Returns autocomplete suggestions for a query.

**Query Parameters:**

- `q` (required): The search query
- `limit` (optional): Max suggestions (default: 5, max: 10)

**Response:**

```json
{
  "query": "python programming",
  "suggestions": [
    {
      "completed_sentence": "python programming language",
      "source_text": "intro.txt",
      "offset": 42,
      "score": 18
    }
  ],
  "count": 1
}
```

#### `GET /health`

Health check endpoint.

**Response:**

```json
{
  "status": "healthy",
  "service": "sentence-autocomplete-api",
  "completer_ready": true
}
```

## Integration Examples

### With Create React App

1. Copy component files to your project:

```bash
cp react-component/SentenceAutocomplete.jsx src/components/
cp react-component/SentenceAutocomplete.css src/components/
```

2. Import and use:

```jsx
import SentenceAutocomplete from "./components/SentenceAutocomplete";
import "./components/SentenceAutocomplete.css";
```

### With Next.js

1. Create a client component:

```jsx
"use client";

import SentenceAutocomplete from "@/components/SentenceAutocomplete";
import "@/components/SentenceAutocomplete.css";

export default function SearchPage() {
  return <SentenceAutocomplete />;
}
```

### With Vanilla JavaScript

Use the standalone HTML file as a template, or include React via CDN:

```html
<script
  crossorigin
  src="https://unpkg.com/react@18/umd/react.production.min.js"
></script>
<script
  crossorigin
  src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"
></script>
```

## Customization

### Styling

The component uses BEM-style CSS classes that are easy to override:

```css
/* Override input styles */
.sentence-autocomplete .autocomplete-input {
  border-color: #your-color;
  border-radius: 12px;
}

/* Override suggestion styles */
.sentence-autocomplete .suggestion-item {
  padding: 16px;
}

.sentence-autocomplete .suggestion-item:hover {
  background-color: #your-hover-color;
}
```

### Custom API Endpoint

If you're hosting the API on a different domain:

```jsx
<SentenceAutocomplete apiEndpoint="https://your-api.com/autocomplete" />
```

## Keyboard Shortcuts

- **Arrow Down**: Navigate to next suggestion
- **Arrow Up**: Navigate to previous suggestion
- **Enter**: Select current suggestion
- **Escape**: Close suggestions
- **Tab**: Show all suggestions

## Performance

- **Debouncing**: 300ms delay on typing to prevent excessive API calls
- **Caching**: Backend caches results for instant responses
- **Lazy Loading**: Suggestions load only when needed
- **Optimized Rendering**: React optimizations prevent unnecessary re-renders

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari 12+
- iOS Safari 12+
- Chrome Android

## Security

### CORS Configuration

The API server enables CORS for all origins by default. For production, restrict to specific domains:

```python
from flask_cors import CORS

CORS(app, resources={
    r"/autocomplete": {"origins": ["https://your-domain.com"]}
})
```

### Rate Limiting

For production, add rate limiting:

```python
from flask_limiter import Limiter

limiter = Limiter(app, default_limits=["100 per minute"])
```

## Production Deployment

### Frontend

Build and deploy your React app as usual:

```bash
npm run build
# Deploy build/ folder to your hosting service
```

### Backend

For production, use a production WSGI server:

```bash
pip install gunicorn

gunicorn -w 4 -b 0.0.0.0:5000 api_server:app
```

Or use Docker:

```dockerfile
FROM python:3.9
WORKDIR /app
COPY . .
RUN pip install flask flask-cors gunicorn
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "react-component.api_server:app"]
```

## Troubleshooting

### "Failed to fetch suggestions"

- Ensure the API server is running: `python react-component/api_server.py --data ./Data`
- Check the browser console for network errors
- Verify CORS is enabled on the API server

### Slow Performance

- Check the data directory size (large datasets take longer to index)
- Consider caching the completer instance (automatic in the API server)
- Increase debounce delay: set a higher timeout in the component

### No Suggestions Appearing

- Check `minChars` prop (default is 2 characters)
- Verify the query matches data in your dataset
- Check API response in browser DevTools Network tab

## License

This component is part of the Sentence Autocomplete project.

## Support

For issues and questions:

- Check the main project README
- Review the example.html for working integration
- Check browser console for errors
