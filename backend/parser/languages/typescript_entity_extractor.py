from pathlib import Path

from backend.parser.languages.entity_extractor import (
    BaseEntityExtractor,
)


class TypeScriptEntityExtractor(BaseEntityExtractor):
    """
    Extract classes, methods, functions, and imports
    from a TypeScript Tree-sitter AST.
    """

    def extract(
        self,
        tree,
        source_code: str,
        file_path: str,
    ) -> list[dict]:

        entities = []

        def get_node_text(node) -> str:
            return source_code[
                node.start_byte:node.end_byte
            ]

        def visit(node):

            if node.type == "class_declaration":
                name_node = node.child_by_field_name("name")

                if name_node:
                    entities.append(
                        {
                            "entity_type": "class",
                            "name": get_node_text(name_node),
                            "file": str(Path(file_path)),
                            "language": "typescript",
                            "start_line": node.start_point[0] + 1,
                            "end_line": node.end_point[0] + 1,
                        }
                    )

            elif node.type == "method_definition":
                name_node = node.child_by_field_name("name")

                if name_node:
                    entities.append(
                        {
                            "entity_type": "method",
                            "name": get_node_text(name_node),
                            "file": str(Path(file_path)),
                            "language": "typescript",
                            "start_line": node.start_point[0] + 1,
                            "end_line": node.end_point[0] + 1,
                        }
                    )

            elif node.type == "function_declaration":
                name_node = node.child_by_field_name("name")

                if name_node:
                    entities.append(
                        {
                            "entity_type": "function",
                            "name": get_node_text(name_node),
                            "file": str(Path(file_path)),
                            "language": "typescript",
                            "start_line": node.start_point[0] + 1,
                            "end_line": node.end_point[0] + 1,
                        }
                    )

            elif node.type == "import_statement":
                entities.append(
                    {
                        "entity_type": "import",
                        "name": get_node_text(node),
                        "file": str(Path(file_path)),
                        "language": "typescript",
                        "start_line": node.start_point[0] + 1,
                        "end_line": node.end_point[0] + 1,
                    }
                )

            for child in node.children:
                visit(child)

        visit(tree.root_node)

        return entities