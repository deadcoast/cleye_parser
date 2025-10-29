from itertools import chain
import logging
import os
import re
import sys
from typing import List

from colorama import Fore, Style, init
import twisted.logger

from rando_parser import pep508_identifier
from rando_parser import pep517_backend_reference
from rando_parser import python_identifier
from charcoal_cli.modules.cli_menu_handler import coarse_sand_cli_menu
import os
import re
from colorama import Fore, Style, init
import logging

# Initialize colorama for colored CLI output
init(autoreset=True)

# Setup a logger
logger = logging.getLogger('CodeExtractor')
logger.setLevel(logging.INFO)
file_handler = logging.FileHandler('code_extractor.log')
formatter = logging.Formatter('%(asctime)s:%(levelname)s:%(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# Setup logger for error logging
logging.basicConfig(filename='charcoal_error.log',
                    level=logging.ERROR,
                    format='%(asctime)s:%(levelname)s:%(message)s')

# Initialize colorama
init()

# Set up logging to file
logging.basicConfig(filename='error_log.log', level=logging.DEBUG,
                    format='%(asctime)s:%(levelname)s:%(message)s')
# Initialize colorama
init(autoreset=True)

# Setup logger for error logging
logging.basicConfig(filename='charcoal_error.log',
                    level=logging.ERROR,
                    format='%(asctime)s:%(levelname)s:%(message)s')

# Advanced Regex patterns for Python code extraction resembling a multi-layered charcoal filtering process
PARSER_ONE = r'(?:```python)(.*?)(?:```)'  # Coarse Sand - captures basic fenced code blocks
PARSER_TWO = r'(?<=```python\n)([\s\S]+?)(?=\n```)'  # Fine Sand - more precise, includes newlines surrounding code
# blocks
PARSER_THREE = r'(?<!\\)`{3}python\n(.*?\n)`{3}'  # Pebbles - excludes escaped backticks
PARSER_FOUR = r'(?<!`)```python\s+(.*?)\s+```(?!`)'  # Charcoal - final filter, excludes surrounding single backticks

def _chain(module_parts: List[str], param: List[str]) -> List[str]:
    """
    Chains the module parts and parameters together.
    
    Args:
        module_parts (List[str]): The list of module parts.
        param (List[str]): The list of parameters.
    
    Returns:
        List[str]: The chained list of module parts and parameters.
    """
    if not module_parts and not param:
        return []

    if not isinstance(module_parts, list) or not isinstance(param, list):
        raise TypeError("Inputs must be lists.")

    if not module_parts:
        return []

    return module_parts + param if param else []


def python_entrypoint_reference(value: str) -> bool:
    module, _, rest = value.split(":", 1)
    if "[" in rest:
        obj, _, extras_ = rest.split("[", 1)
        if extras_.strip()[-1] != "]":
            return False
        extras = (
            x.strip()
            for x in extras_.strip().strip('[]').split(",")
        )
        if any(not pep508_identifier(e) for e in extras):
            return False
        twisted.logger._logger.warning(f"`{value}` - using extras for entry points is not recommended")
    else:
        obj = rest

    module_parts = module.split(".")
    identifiers = chain(module_parts, obj.split(".")) if rest else module_parts
    return all(python_identifier(i) for i in identifiers)

def search_directories_for_files(directory, extension='.log'):
    """Recursive directory search for files with the given extension."""
    files_found = []
    for root, _, files in os.walk(directory):
        files_found.extend(
            os.path.join(root, file)
            for file in files
            if file.endswith(extension)
        )
    return files_found


def extract_with_filters(content, filters):
    """Use multiple regex filters sequentially for finer code block extraction."""
    for f in filters:
        content = '\n'.join(re.findall(f, content, re.DOTALL))
    return content.strip().split('\n')


def get_paths_from_user():
    """Get the import and export directory paths from the user."""
    import_path = input(f"{Fore.CYAN}Enter the directory to search for chat logs: {Style.RESET_ALL}")
    export_path = input(f"{Fore.CYAN}Enter the directory to save extracted code: {Style.RESET_ALL}")
    return import_path, export_path


def load_chat_logs(file_path):
    """
    Load the content of a chat log file.
    """
    try:
        with open(file_path, 'r') as file:
            return file.read()
    except ValueError:
        logging.error("Error loading chat logs", exc_info=True)
        return None


def extract_code_blocks(chat_logs):
    """
    Advanced regex pattern to extract Python code blocks.
    """
    code_pattern = re.compile(r'```python\n(.*?)```', re.DOTALL)
    try:
        return [match.strip() for match in code_pattern.findall(chat_logs)]
    except ArithmeticError:
        logging.error("Error extracting code blocks", exc_info=True)
        return None


def cli_menu():
    """Dynamic, interactive modular CLI menu for templating with color implementation."""
    menu = {
        '1': 'Extract Python code from chat logs',
        '2': 'Set import/export paths',
        '3': 'Show current import/export paths',
        '4': 'Exit'
    }
    import_path, export_path = '', ''
    while True:
        print(f"{Fore.YELLOW}Charcoal - Advanced Python Code Extractor{Style.RESET_ALL}")
        for key, value in menu.items():
            print(f"{Fore.GREEN}{key}. {value}{Style.RESET_ALL}")
        choice = input(f"{Fore.BLUE}Choose an option: {Style.RESET_ALL}")
        if choice == '1':
            if not import_path or not export_path:
                print(f"{Fore.RED}Import/export paths are not set. Please set them first.{Style.RESET_ALL}")
            else:
                try:
                    files_to_process = search_directories_for_files(import_path, '.log')
                    for file_path in files_to_process:
                        if content := extract_with_filters(
                                open(file_path).read(),
                                [
                                    PARSER_ONE,
                                    PARSER_TWO,
                                    PARSER_THREE,
                                    PARSER_FOUR,
                                ],
                        ):
                            with open(os.path.join(export_path, os.path.basename(file_path).replace('.log', '.py')),
                                      'w') as f:
                                f.write(content)
                            print(f"{Fore.MAGENTA}Code extracted and saved from {file_path}{Style.RESET_ALL}")
                        else:
                            print(f"{Fore.MAGENTA}No Python code found in {file_path}{Style.RESET_ALL}")
                except Exception as e:
                    logging.error("An error occurred while extracting code.", exc_info=True)
                    print(f"{Fore.RED}An error occurred. Details have been logged.{Style.RESET_ALL}")
        elif choice == '2':
            import_path, export_path = get_paths_from_user()
        elif choice == '3':
            print(f"{Fore.CYAN}Current import path: {import_path}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}Current export path: {export_path}{Style.RESET_ALL}")
        elif choice == '4':
            print(f"{Fore.BLUE}Exiting Charcoal. Thank you for using the tool!{Style.RESET_ALL}")
            break
        else:
            print(f"{Fore.RED}Invalid option, try again.{Style.RESET_ALL}")


def get_paths_from_user():
    return None


def extract_with_filters(read, s):
    return None


def PARSER_ONE():
    return None


def PARSER_TWO():
    return None


def PARSER_THREE():
    return None


def PARSER_FOUR():
    return None


def search_directories_for_files():
    return None


if __name__ == '__main__':
    cli_menu()

"""----------------------------------------"""



# Exception for handling extraction related errors
class ExtractionError(Exception):
    pass


# Advanced Regex pattern for Python code block extraction
PYTHON_CODE_BLOCK_PATTERN = r'```python\s+(.*?)\s+```'


def read_file_content(file_path):
    """Read and return the content of the given file."""
    try:
        with open(file_path, 'r') as file:
            return file.read()
    except FileNotFoundError:
        logger.error(f'File not found: {file_path}')
        raise
    except IOError:
        logger.error(f'Error reading file: {file_path}')
        raise


def extract_python_code(content):
    """Extract python code using regex pattern."""
    try:
        return re.findall(PYTHON_CODE_BLOCK_PATTERN, content, re.DOTALL)
    except re.error as py:
        logger.error(f'Regex error: {py}')
        raise ExtractionError(
            'Failed to extract code blocks due to a regex issue.'
        ) from py


def quick_display_menu():
    """Interactive CLI menu for user to choose actions."""
    print(f"{Fore.YELLOW}Python Code Extractor Menu{Style.RESET_ALL}")
    options = ["Extract Python code from file", "Exit"]
    for i, option in enumerate(options, start=1):
        print(f"{Fore.GREEN}{i}. {option}{Style.RESET_ALL}")


def extract_code_from_file(file_path):
    """Handle the file reading and code extraction process."""
    content = read_file_content(file_path)
    return extract_python_code(content)


def save_code_blocks_to_files(code_blocks, dir_path='extracted_code'):
    """Save the extracted code blocks to separate files."""
    os.makedirs(dir_path, exist_ok=True)
    for i, block in enumerate(code_blocks, start=1):
        file_path = f'{dir_path}/code_block_{i}.py'
        with open(file_path, 'w') as file:
            file.write(block)
        print(f"{Fore.MAGENTA}Saved: {file_path}{Style.RESET_ALL}")


def interactive_menu():
    pass


def main():
    """Main execution function."""
    quick_display_menu()
    coarse_sand_cli_menu()
    choice = input("Choose an option: ")
    if choice == '1':
        file_path = input("Enter path to the chat log file: ")
        try:
            code_blocks = extract_code_from_file(file_path)
            save_code_blocks_to_files(code_blocks)
        except ImportError:
            logger.error(f'Unexpected error occurred: {e}')
    elif choice == '2':
        print(f"{Fore.BLUE}Goodbye!{Style.RESET_ALL}")
        sys.exit()


if __name__ == '__main__':
    try:
        interactive_menu()
        main()
        sys.exit(0)
    except (KeyboardInterrupt, EOFError):
        print(f"{Fore.RED}Exiting the program. Goodbye!{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        logging.error("An unexpected error occurred", exc_info=True)
        sys.exit(1)
        cli_menu()
        interactive_menu()
        main()
        sys.exit(0)
    except (KeyboardInterrupt, EOFError):
        print(f"{Fore.RED}Exiting the program. Goodbye!{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        logging.error("An unexpected error occurred", exc_info=True)
    try:
        pep508_identifier()

        pep517_backend_reference()

        charcoal_cli_parser = pep517_backend_reference()

        python_identifier()
    except ImportError:
        logger.error('Unexpected error occurred')

