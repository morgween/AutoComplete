import React, { useState, useEffect, useRef } from 'react';
import './SentenceAutocomplete.css';

/**
 * sentenceAutocomplete Component
 *
 * a React component that provides intelligent sentence autocomplete functionality.
 * can be easily integrated into any website.
 *
 * @param {Object} props - component props
 * @param {string} props.apiEndpoint - backend API endpoint URL (default: 'http://localhost:5000/autocomplete')
 * @param {string} props.placeholder - input placeholder text
 * @param {number} props.minChars - minimum characters before showing suggestions (default: 2)
 * @param {number} props.maxSuggestions - maximum number of suggestions to display (default: 5)
 * @param {Function} props.onSelect - callback when a suggestion is selected
 * @param {string} props.className - additional CSS class names
 */
const SentenceAutocomplete = ({
  apiEndpoint = 'http://localhost:5000/autocomplete',
  placeholder = 'Start typing...',
  minChars = 2,
  maxSuggestions = 5,
  onSelect = null,
  className = ''
}) => {
  const [inputValue, setInputValue] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const [error, setError] = useState(null);

  const inputRef = useRef(null);
  const suggestionsRef = useRef(null);
  const debounceTimer = useRef(null);

  // fetch suggestions from backend API
  const fetchSuggestions = async (query) => {
    if (query.length < minChars) {
      setSuggestions([]);
      setShowSuggestions(false);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch(`${apiEndpoint}?q=${encodeURIComponent(query)}&limit=${maxSuggestions}`);

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();
      setSuggestions(data.suggestions || []);
      setShowSuggestions(true);
      setSelectedIndex(-1);
    } catch (err) {
      console.error('Autocomplete error:', err);
      setError('Failed to fetch suggestions');
      setSuggestions([]);
    } finally {
      setIsLoading(false);
    }
  };

  // debounced input handler
  const handleInputChange = (e) => {
    const value = e.target.value;
    setInputValue(value);

    // clear previous timer
    if (debounceTimer.current) {
      clearTimeout(debounceTimer.current);
    }

    // debounce API calls by 300ms
    debounceTimer.current = setTimeout(() => {
      fetchSuggestions(value);
    }, 300);
  };

  // handle suggestion selection
  const selectSuggestion = (suggestion) => {
    setInputValue(suggestion.completed_sentence);
    setShowSuggestions(false);
    setSuggestions([]);
    setSelectedIndex(-1);

    if (onSelect) {
      onSelect(suggestion);
    }
  };

  // keyboard navigation
  const handleKeyDown = (e) => {
    if (!showSuggestions || suggestions.length === 0) return;

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex((prev) =>
          prev < suggestions.length - 1 ? prev + 1 : prev
        );
        break;

      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex((prev) => prev > 0 ? prev - 1 : -1);
        break;

      case 'Enter':
        e.preventDefault();
        if (selectedIndex >= 0 && selectedIndex < suggestions.length) {
          selectSuggestion(suggestions[selectedIndex]);
        }
        break;

      case 'Escape':
        setShowSuggestions(false);
        setSelectedIndex(-1);
        break;

      default:
        break;
    }
  };

  // close suggestions when clicking outside
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (
        inputRef.current && !inputRef.current.contains(e.target) &&
        suggestionsRef.current && !suggestionsRef.current.contains(e.target)
      ) {
        setShowSuggestions(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // scroll selected item into view
  useEffect(() => {
    if (selectedIndex >= 0 && suggestionsRef.current) {
      const selectedElement = suggestionsRef.current.children[selectedIndex];
      if (selectedElement) {
        selectedElement.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      }
    }
  }, [selectedIndex]);

  return (
    <div className={`sentence-autocomplete ${className}`}>
      <div className="autocomplete-input-wrapper">
        <input
          ref={inputRef}
          type="text"
          className="autocomplete-input"
          placeholder={placeholder}
          value={inputValue}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          onFocus={() => suggestions.length > 0 && setShowSuggestions(true)}
          autoComplete="off"
        />
        {isLoading && (
          <div className="autocomplete-loading">
            <span className="loading-spinner"></span>
          </div>
        )}
      </div>

      {showSuggestions && suggestions.length > 0 && (
        <ul
          ref={suggestionsRef}
          className="autocomplete-suggestions"
          role="listbox"
        >
          {suggestions.map((suggestion, index) => (
            <li
              key={index}
              className={`suggestion-item ${index === selectedIndex ? 'selected' : ''}`}
              onClick={() => selectSuggestion(suggestion)}
              onMouseEnter={() => setSelectedIndex(index)}
              role="option"
              aria-selected={index === selectedIndex}
            >
              <div className="suggestion-text">
                {suggestion.completed_sentence}
              </div>
              <div className="suggestion-meta">
                <span className="suggestion-source">{suggestion.source_text}</span>
                <span className="suggestion-score">Score: {suggestion.score}</span>
              </div>
            </li>
          ))}
        </ul>
      )}

      {error && (
        <div className="autocomplete-error">
          ⚠ {error}
        </div>
      )}
    </div>
  );
};

export default SentenceAutocomplete;
