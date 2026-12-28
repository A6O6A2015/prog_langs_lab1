
from pathlib import Path
from lark import Lark, Tree, Token
from lark.exceptions import UnexpectedInput


GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")

GRAMMAR_PATH = Path(__file__).with_name("grammar.lark")

NONTERMINAL_COLOR = "#C9DDF5"
TERMINAL_COLOR = "#FFF2C6"

with open(GRAMMAR_PATH, "r", encoding="utf-8") as f:
    GRAMMAR = f.read()


_parser = Lark(
    GRAMMAR,
    parser="lalr",
    lexer="contextual",
    start="start",
    propagate_positions=True,
    keep_all_tokens=True,
)


def parse_text(text: str):
    """
    Разбирает исходный текст.

    Возвращает:
        tree: дерево разбора или None
        errors: список сообщений об ошибках
    """
    errors = []

    try:
        tree = _parser.parse(text)
        return tree, errors

    except UnexpectedInput as exc:
        message = (
            f"Синтаксическая ошибка в строке {exc.line}, "
            f"столбце {exc.column}: {exc}"
        )
        errors.append(message)
        return None, errors

    except Exception as exc:
        errors.append(f"Ошибка анализа: {exc}")
        return None, errors



def tree_to_dot(tree):
    lines = [
        "digraph SyntaxTree {",
        '    graph [ordering="out", rankdir=TB, splines=true, nodesep=0.25, ranksep=0.45];',
        '    node [shape=ellipse, style="filled", fontname="Arial", fontsize=10];',
        '    edge [arrowhead=normal, color="#555555"];',
    ]

    counter = 0

    # Названия узлов грамматики
    rule_names = {
        "start": "source",
        "source": "source",
        "source_item": "sourceItem",
        "func_def": "funcDef",
        "func_signature": "funcSignature",
        "arg_list": "argList",
        "arg_def": "argDef",
        "type_ref": "typeRef",
        "base_type": "typeRef",
        "array_suffix": "arraySuffix",
        "block": "block",
        "statement": "statement",
        "var_decl": "varDecl",
        "var_item": "varItem",
        "if_stmt": "if",
        "while_stmt": "while",
        "do_while_stmt": "doWhile",
        "for_stmt": "for",
        "break_stmt": "break",
        "return_stmt": "return",
        "expr_stmt": "statement",
        "binary": "expr",
        "assignment": "expr",
        "unary": "expr",
        "identifier": "expr",
        "grouped": "expr",
        "call": "expr",
        "indexer": "expr",
        "postfix_op": "expr",
        "bool_literal": "bool",
        "string_literal": "expr",
        "char_literal": "expr",
        "hex_literal": "hex",
        "bits_literal": "bits",
        "dec_literal": "dec",
        "array_initializer": "initializer",
    }

    def escape(value):
        return (
            str(value)
            .replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("\n", "\\n")
            .replace("\r", "")
        )

    def add_node(label, color):
        nonlocal counter

        node_id = f"node{counter}"
        counter += 1

        lines.append(
            f'    {node_id} [label="{escape(label)}", '
            f'fillcolor="{color}"];'
        )

        return node_id

    def visit(node, parent=None):
        if isinstance(node, Tree):

            # Убираем корневой узел start
            if str(node.data) == "start":
                for child in node.children:
                    visit(child, parent)
                return

            # Убираем func_def, соединяя его детей напрямую с sourceItem
            if str(node.data) == "func_def":
                for child in node.children:
                    visit(child, parent)
                return

            label = rule_names.get(str(node.data), str(node.data))

            node_id = add_node(label, NONTERMINAL_COLOR)

            if parent is not None:
                lines.append(f"    {parent} -> {node_id};")

            for child in node.children:
                visit(child, node_id)

            return

        if isinstance(node, Token):
            node_id = add_node(str(node), TERMINAL_COLOR)
            if parent is not None:
                lines.append(f"    {parent} -> {node_id};")
            return

        node_id = add_node(str(node), TERMINAL_COLOR)

        if parent is not None:
            lines.append(f"    {parent} -> {node_id};")

        return node_id

    visit(tree)

    lines.append("}")
    return "\n".join(lines)



def write_dot(tree: Tree, output_path: str):
    """
    Записывает дерево разбора в DOT-файл.
    """
    dot = tree_to_dot(tree)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(dot)
