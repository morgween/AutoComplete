"""
Flask API Server for Sentence Autocomplete

This server provides a REST API endpoint that the React component can call
to get autocomplete suggestions.

Usage:
    python api_server.py --data ./Data --port 5000
"""

from bin.utils.DP import DataParser
from bin.Completer import SentenceCompleter
import sys
import os
import argparse
from flask import Flask, request, jsonify
from flask_cors import CORS
import logging

# add parent directory to path to import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


app = Flask(__name__)
CORS(app)  # enable flask CORS for all routes

# global completer instance
completer = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.route('/health', methods=['GET'])
def health_check():
    """health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'sentence-autocomplete-api',
        'completer_ready': completer is not None
    })


@app.route('/autocomplete', methods=['GET'])
def autocomplete():
    """
    autocomplete endpoint

    query parameters:
        q (str): query string to autocomplete
        limit (int, optional): maximum number of suggestions (default: 5)

    returns:
        JSON response with suggestions list
    """
    if completer is None:
        return jsonify({
            'error': 'Completer not initialized',
            'suggestions': []
        }), 500

    # get query parameter
    query = request.args.get('q', '').strip()
    limit = min(int(request.args.get('limit', 5)), 10)  # max 10 suggestions

    if not query:
        return jsonify({
            'query': query,
            'suggestions': []
        })

    try:
        # get completions from the completer
        completions = completer.get_best_k_completions(query)

        # limit results
        completions = completions[:limit]

        # convert to JSON-serializable format
        suggestions = [
            {
                'completed_sentence': comp.completed_sentence,
                'source_text': comp.source_text,
                'offset': comp.offset,
                'score': comp.score
            }
            for comp in completions
        ]

        logger.info(f"Query: '{query}' -> {len(suggestions)} suggestions")

        return jsonify({
            'query': query,
            'suggestions': suggestions,
            'count': len(suggestions)
        })

    except Exception as e:
        logger.error(f"Error processing query '{query}': {e}")
        return jsonify({
            'error': 'Internal server error',
            'suggestions': []
        }), 500


def initialize_completer(data_path):
    """initialize the sentence completer with data"""
    global completer

    logger.info(f"Loading data from: {data_path}")

    try:
        # parse data files
        data_parser = DataParser(data_path)
        lines = data_parser.get_lines()

        logger.info(f"Parsed {len(lines)} sentences")

        # build completer
        completer = SentenceCompleter()

        for i, (sentence, filename, offset) in enumerate(lines):
            completer.add_sentence(sentence, filename, offset)

            # progress indicator
            if (i + 1) % 1000 == 0:
                logger.info(f"Indexed {i + 1} sentences...")

        logger.info(f"✓ Completer initialized with {len(lines)} sentences")

    except Exception as e:
        logger.error(f"Failed to initialize completer: {e}")
        raise


def main():
    """main entry point"""
    parser = argparse.ArgumentParser(
        description='Sentence Autocomplete API Server')
    parser.add_argument('--data', type=str, required=True,
                        help='Path to directory containing data files')
    parser.add_argument('--port', type=int, default=5000,
                        help='Port to run the server on (default: 5000)')
    parser.add_argument('--host', type=str, default='0.0.0.0',
                        help='Host to bind to (default: 0.0.0.0)')
    parser.add_argument('--debug', action='store_true',
                        help='Run in debug mode')

    args = parser.parse_args()

    # validate data path
    if not os.path.exists(args.data):
        logger.error(f"Data path does not exist: {args.data}")
        return

    # initialize completer
    logger.info("Initializing autocomplete engine...")
    initialize_completer(args.data)

    # start Flask server
    logger.info(f"Starting API server on {args.host}:{args.port}")
    logger.info(f"API endpoint: http://{args.host}:{args.port}/autocomplete")
    logger.info(f"Health check: http://{args.host}:{args.port}/health")

    app.run(
        host=args.host,
        port=args.port,
        debug=args.debug,
        threaded=True
    )


if __name__ == '__main__':
    main()
