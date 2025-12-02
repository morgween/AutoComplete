from bin.utils.DP import DataParser
from bin.Completer import SentenceCompleter
from bin.utils.Logger import setup_logger, log_performance, get_session_id
from prompt_toolkit import prompt
from prompt_toolkit.completion import Completer, Completion
import time
import pickle
import os
import argparse

# set up application logger
logger = setup_logger('cli', console_output=False)


class LiveAutoCompleter(Completer):
    """ custom completer for prompt_toolkit that uses SentenceCompleter """

    def __init__(self, sentence_completer):
        self.sentence_completer = sentence_completer

    def get_completions(self, document, complete_event):
        text = document.text
        # only show completions if user has typed 2+ characters
        if len(text) < 2:
            return

        completions = self.sentence_completer.get_best_k_completions(text)
        for completion in completions:
            # Show the full sentence as completion
            yield Completion(
                completion.completed_sentence,
                start_position=-len(text),
                display=f"{completion.completed_sentence} (score: {completion.score})",
                display_meta=f"{completion.source_text}:{completion.offset}"
            )


def load_or_build_completer(data_path):
    """
    load completer from cache or build from data path.

    PERFORMANCE OPTIMIZATION: caches the complete SentenceCompleter with
    the tree already built, avoiding expensive re-indexing on each startup.

    args:
        data_path: path to directory containing data files

    returns:
        tuple of (SentenceCompleter, data_path_used)

    raises:
        exception: if loading/building fails
    """
    cache_file = 'completer_cache.pkl'
    # try to load complete completer from cache first
    if os.path.exists(cache_file):
        try:
            start_time = time.time()
            with open(cache_file, 'rb') as f:
                cached_data = pickle.load(f)

            # verify cache is for the same data path
            if cached_data.get('data_path') == data_path:
                completer = cached_data.get('completer')
                if completer is not None:
                    end_time = time.time()
                    duration = end_time - start_time
                    logger.info(f"Loaded completer from cache in {duration:.4f} seconds")
                    log_performance(logger, "Load from cache", duration, f"{len(completer.sentences)} sentences")
                    print(f"Loaded from cache ({duration:.1f}s)")
                    return completer
            else:
                logger.info("Cache is for different data path, rebuilding...")
        except (pickle.UnpicklingError, EOFError, AttributeError) as e:
            logger.warning(f"Failed to load cache: {e}. Rebuilding from source.")
            try:
                os.remove(cache_file)
                logger.info(f"Removed corrupt cache file: {cache_file}")
            except OSError:
                pass
        except Exception as e:
            logger.warning(f"Unexpected error loading cache: {e}. Rebuilding from source.")

    # build completer from source
    logger.info(f"Building completer from data path: {data_path}")
    print("Building index...")
    try:
        # load and parse data
        start_time = time.time()
        data_parser = DataParser(data_path)
        parse_time = time.time()
        parse_duration = parse_time - start_time
        logger.info(f"Data parsed in {parse_duration:.2f} seconds")
        log_performance(logger, "Parse data", parse_duration)

        # build completer index
        lines = data_parser.get_lines()
        completer = SentenceCompleter()

        for i, (sentence, filename, offset) in enumerate(lines):
            completer.add_sentence(sentence, filename, offset)

            # progress indicator for large datasets
            if (i + 1) % 1000 == 0:
                print(f"Indexed {i + 1} sentences...", end='\r')

        end_time = time.time()
        total_time = end_time - start_time
        index_time = end_time - parse_time

        print(f"Indexed {len(lines)} sentences ({total_time:.1f}s)")
        logger.info(f"Completer built: {total_time:.2f}s total " +
                    f"(parse: {parse_time - start_time:.2f}s, index: {index_time:.2f}s)")
        log_performance(logger, "Build completer", total_time, f"{len(lines)} sentences indexed")

        return completer

    except FileNotFoundError as e:
        logger.error(f"Data path not found: {e}")
        raise
    except Exception as e:
        logger.error(f"Failed to build completer: {e}")
        raise


def main(data_path):
    """
    main entry point for the autocomplete application.

    args:
        data_path: path to directory containing data files
    """
    if not os.path.exists(data_path):
        logger.error(f"Data path does not exist: {data_path}")
        print(f"Error: Data path '{data_path}' does not exist.")
        print(f"Usage: python cli.py --data ./Data")
        return

    logger.info(f"=== Starting Sentence Autocomplete Session {get_session_id()} ===")

    try:
        # load or build completer (with caching for fast startup)
        completer = load_or_build_completer(data_path)

        if completer is None:
            logger.error("Failed to initialize completer - completer is None")
            print("Error: Failed to initialize. No sentences found.")
            return

        logger.info(f"Completer ready with {completer.index} sentences indexed")

        # create live autocompleter for prompt_toolkit
        live_completer = LiveAutoCompleter(completer)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        logger.error(f"File not found: {e}", exc_info=True)
        return
    except Exception as e:
        print(f"Error: {e}")
        logger.error(f"Initialization error: {e}", exc_info=True)
        return

    print("\nSentence Autocomplete")
    print("Start typing to see suggestions. Press Ctrl+C to exit.\n")

    logger.info("Starting interactive session")
    query_count = 0

    try:
        while True:
            try:
                # use prompt_toolkit for live autocomplete
                user_input = prompt(
                    'Search: ',
                    completer=live_completer,
                    complete_while_typing=True  # show suggestions as you type
                )

                if not user_input.strip():
                    continue

                query_count += 1
                logger.debug(f"Query #{query_count}: '{user_input}'")

                # show top 5 completions
                completions = completer.get_best_k_completions(user_input)
                if completions:
                    print()
                    for idx, comp in enumerate(completions, 1):
                        print(f"{idx}. {comp}")
                    print()
                else:
                    print("No suggestions found.\n")

            except KeyboardInterrupt:
                logger.info(f"Session interrupted by user (Ctrl+C). Processed {query_count} queries")
                print("\nGoodbye!")
                break
            except EOFError:
                logger.info(f"Session ended by user (Ctrl+D). Processed {query_count} queries")
                print("\nGoodbye!")
                break

    finally:
        logger.info(f"Session ended. Total queries: {query_count}")
        # save completer cache on exit for fast startup next time
        try:
            cache_data = {
                'completer': completer,
                'data_path': data_path
            }
            with open('completer_cache.pkl', 'wb') as f:
                pickle.dump(cache_data, f)
            logger.info("Completer cached to 'completer_cache.pkl'.")
            print("✓ Cache saved.")
        except (IOError, pickle.PicklingError) as e:
            logger.error(f"Failed to save cache: {e}", exc_info=True)
            print(f"⚠ Warning: Failed to save cache: {e}")
        except Exception as e:
            logger.error(f"Unexpected error saving cache: {e}", exc_info=True)
            print(f"⚠ Warning: Could not save cache.")


if __name__ == "__main__":
    # set up command-line argument parsing
    parser = argparse.ArgumentParser(description="Sentence Autocomplete CLI")
    parser.add_argument("-d", "--data", type=str, required=True,
                        help="Path to the directory containing the data files")
    parser.add_argument("--debug", action="store_true",
                        help="Enable debug logging")
    args = parser.parse_args()

    # configure log level 
    import logging
    if args.debug:
        logger.setLevel(logging.DEBUG)
        # also update all module loggers to DEBUG
        logging.getLogger('bin.Completer').setLevel(logging.DEBUG)
        logging.getLogger('bin.ds.Tree').setLevel(logging.DEBUG)
        logging.getLogger('bin.utils.DP').setLevel(logging.DEBUG)
        logging.getLogger('bin.utils.Scorer').setLevel(logging.DEBUG)
        logger.info("=" * 60)
        logger.info("Debug logging enabled")
        logger.info("Sentence Autocomplete Application Starting")
        logger.info(f"Session ID: {get_session_id()}")
        logger.info(f"Data path: {args.data}")
        logger.info("=" * 60)
    else:
        # in normal mode, only log to file (no console noise)
        logger.setLevel(logging.WARNING)

    main(args.data)
