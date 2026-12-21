"""C99 style checker. Run in the course image, from the submission directory."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from clang.cindex import CursorKind as K
from clang.cindex import Index, LinkageKind, TokenKind, TypeKind

ARGS = ["-std=c99", "-iquote", ".", "-x", "c"]


def configuration(folder):
    return {
        name: (folder / name).read_text()
        for name in ("style.yml", "clang-tidy.yml", "clang-format")
    }


class Checker:
    def __init__(self, config, paths, injected=(), headers=None):
        self.rules = yaml.safe_load(config["style.yml"])
        self.tidy = yaml.safe_load(config["clang-tidy.yml"])
        self.tidy["CheckOptions"].append(
            dict(
                key="readability-function-size.ParameterThreshold",
                value=str(self.rules["max_parameters"]),
            )
        )
        self.format = config["clang-format"]
        self.paths = {str(Path(p)) for p in paths}
        self.local = self.paths.union(injected)
        self.headers = headers
        self.index = Index.create()
        self.errors = []
        self.warnings = []
        self.status = 0

    def report(self, line, rule, message, stage=12):
        advisory = rule in self.rules["warnings"]
        dest = self.warnings if advisory else self.errors
        if not advisory:
            self.status = self.status or stage
        if len(dest) < 10:
            dest.append(f"{self.path}:{line} [{rule}] {message[:180]}")

    def tokens(self, tu):
        # Use original file tokens, including directives and comments. Never
        # interpret keywords or comment markers inside string literals.
        self.code = {}
        sizeof_line = None
        for token in tu.get_tokens(extent=tu.cursor.extent):
            line = token.location.line
            value = token.spelling
            if token.kind == TokenKind.COMMENT:
                if re.search(
                    r"\bclang-format\s+off\b|\bNOLINT(?:NEXTLINE|BEGIN|END)?\b", value
                ):
                    self.report(
                        line, "suppression", "Remove the lint or format suppression."
                    )
                continue
            if sizeof_line and value != "(":
                self.report(
                    sizeof_line,
                    "sizeof",
                    "Enclose the operand of sizeof in parentheses.",
                )
            sizeof_line = line if value == "sizeof" else None
            self.code.setdefault(line, []).append(value)
            if token.kind in (TokenKind.IDENTIFIER, TokenKind.KEYWORD) and (
                value.startswith("__builtin_")
                or value in {"__attribute__", "__asm__", "_Pragma"}
            ):
                self.report(line, "extension", "Compiler extensions are forbidden.")
        for line, words in self.code.items():
            if words[0] not in ("#", "%:") or len(words) < 2:
                continue
            if words[1] in ("pragma", "line", "undef", "include_next", "import"):
                self.report(
                    line, "directive", "Unsupported preprocessor directive.", 13
                )
            if words[1] == "include" and self.headers is not None:
                arg = "".join(words[2:])
                name = arg[1:-1]
                quoted = arg.startswith('"') and arg.endswith('"')
                system = arg.startswith("<") and arg.endswith(">")
                local = (
                    name in self.local
                    or str(Path(self.path).parent / name) in self.local
                )
                if not (
                    (system or quoted)
                    and name in self.headers
                    or quoted
                    and local
                    and name.endswith(".h")
                ):
                    self.report(line, "include", "Use an authorized header.", 13)
        if self.path.endswith(".h"):
            lines = list(self.code.values())
            guard = re.sub("[^A-Z0-9]+", "_", Path(self.path).name.upper())
            if not (
                len(lines) >= 3
                and lines[0][:2] == ["#", "ifndef"]
                and len(lines[0]) == 3
                and guard in lines[0][2]
                and lines[1][:3] == ["#", "define", lines[0][2]]
                and lines[-1] == ["#", "endif"]
            ):
                self.report(
                    1,
                    "guard",
                    f"Wrap the header in an include guard containing {guard}.",
                )

    def inspect(self, tu):
        functions = set()
        variables = set()
        for decl in tu.cursor.get_children():
            if not decl.location.file or Path(decl.location.file.name) != Path(
                self.path
            ):
                continue
            if decl.kind == K.FUNCTION_DECL:
                if (
                    not decl.is_definition()
                    and len(list(decl.get_arguments())) > self.rules["max_parameters"]
                ):
                    self.report(
                        decl.location.line,
                        "parameters",
                        f"Maximum {self.rules['max_parameters']} parameters.",
                    )
                for body in decl.get_children():
                    if body.kind == K.COMPOUND_STMT:
                        start, end = body.extent.start.line, body.extent.end.line
                        length = sum(i in self.code for i in range(start + 1, end))
                        limit = self.rules["max_body_lines"]
                        if length > limit:
                            self.report(
                                decl.location.line,
                                "body-length",
                                f"{length} body lines, maximum {limit}.",
                            )
                        elif length > self.rules["recommended_body_lines"]:
                            self.report(
                                decl.location.line,
                                "body-length-advice",
                                f"{length} body lines. Consider extracting a helper.",
                            )
            if decl.linkage == LinkageKind.EXTERNAL:
                if decl.kind == K.FUNCTION_DECL and decl.is_definition():
                    functions.add(decl.spelling)
                # Tentative file-scope definitions are not always marked as definitions.
                if decl.kind == K.VAR_DECL and (
                    decl.is_definition() or decl.storage_class.name != "EXTERN"
                ):
                    variables.add(decl.spelling)
            for node in decl.walk_preorder():
                kind = node.kind
                line = node.location.line
                if kind in (K.GOTO_STMT, K.INDIRECT_GOTO_STMT, K.ASM_STMT):
                    self.report(line, "control", "Do not use goto or assembly.")
                elif kind == K.CSTYLE_CAST_EXPR:
                    # Expansion of system macros such as NULL has no local opening paren.
                    token = next(iter(node.get_tokens()), None)
                    if (
                        token
                        and token.spelling == "("
                        and str(Path(token.location.file.name)) in self.paths
                    ):
                        self.report(line, "cast", "Explicit C casts are forbidden.")
                elif kind == K.TYPEDEF_DECL:
                    typ = node.underlying_typedef_type.get_canonical()
                    if (
                        typ.kind != TypeKind.POINTER
                        or typ.get_pointee().kind != TypeKind.FUNCTIONPROTO
                    ):
                        self.report(
                            line,
                            "typedef",
                            "Only function pointer typedefs are allowed.",
                        )
                elif kind in (K.FOR_STMT, K.WHILE_STMT):
                    children = list(node.get_children())
                    if children and children[-1].kind == K.NULL_STMT:
                        self.report(
                            line, "empty-loop", "Use continue for an empty loop."
                        )
        if self.path.endswith(".c"):
            for name, items in (("functions", functions), ("variables", variables)):
                limit = self.rules["max_exported_" + name]
                if len(items) > limit:
                    self.report(
                        1, "exports", f"{len(items)} exported {name}, maximum {limit}."
                    )

    def native(self, tmp):
        fmt = subprocess.run(
            [
                "clang-format-14",
                "--style=file:" + str(tmp / "format"),
                "--dry-run",
                "--Werror",
                "./" + self.path,
            ],
            capture_output=True,
        )
        if fmt.returncode:
            match = re.search(rb":(\d+):\d+: error:", fmt.stderr)
            self.report(
                int(match[1]) if match else 1,
                "format",
                "Apply the course .clang-format with Clang 14.",
                11,
            )
            return
        fixes = tmp / "fixes.yml"
        fixes.unlink(missing_ok=True)
        proc = subprocess.run(
            [
                "clang-tidy-14",
                "-quiet",
                "--config=" + json.dumps(self.tidy),
                "--export-fixes=" + str(fixes),
                "./" + self.path,
                "--",
                *ARGS,
            ],
            capture_output=True,
        )
        if proc.returncode:
            self.report(1, "clang-tidy", "Could not analyze this translation unit.")
            return
        if fixes.exists():
            for diag in yaml.safe_load(fixes.read_bytes())["Diagnostics"]:
                msg = diag["DiagnosticMessage"]
                if Path(msg["FilePath"]).resolve() != Path(self.path).resolve():
                    continue
                if len(self.errors) >= 10 and len(self.warnings) >= 10:
                    break
                line = self.data.count(b"\n", 0, msg["FileOffset"]) + 1
                note = next(iter(diag.get("Notes", [])), None)
                self.report(
                    line,
                    diag["DiagnosticName"],
                    note["Message"] if note else msg["Message"],
                )

    def run(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            (tmp / "format").write_text(self.format)
            for path in sorted(self.paths):
                if not path.endswith((".h", ".c")):
                    continue
                self.path = path
                self.data = Path(path).read_bytes()
                if (
                    not self.data.endswith(b"\n")
                    or self.data.startswith(b"\n")
                    or b"\r" in self.data
                    or b"\n\n\n" in self.data
                ):
                    self.report(
                        1,
                        "lines",
                        "Use LF, a final newline and at most one blank line between blocks.",
                    )
                tu = self.index.parse("./" + path, args=ARGS)
                error = next((d for d in tu.diagnostics if d.severity >= d.Error), None)
                if error:
                    self.report(
                        error.location.line,
                        "parse",
                        "Clang could not parse the C99 source.",
                    )
                    continue
                self.tokens(tu)
                self.native(tmp)
                self.inspect(tu)
        return dict(errors=self.errors, warnings=self.warnings)


if __name__ == "__main__":
    if sys.argv[1:] == ["--stdin"]:
        checker = Checker(**json.load(sys.stdin))
        print(json.dumps(checker.run(), ensure_ascii=False))
    else:
        if len(sys.argv) < 2:
            sys.exit("Usage: style.py FILE.c [FILE.h ...]")
        paths = [Path(p) for p in sys.argv[1:]]
        if any(not p.is_file() or p.suffix not in (".h", ".c") for p in paths):
            sys.exit("Provide existing .c and .h files.")
        checker = Checker(configuration(Path(__file__).resolve().parent), paths)
        for level, messages in checker.run().items():
            for msg in messages:
                print(level, msg)
    sys.exit(checker.status)
