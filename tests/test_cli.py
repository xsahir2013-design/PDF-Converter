from src.gui import build_arg_parser


def test_cli_parser_accepts_headless_arguments():
    parser = build_arg_parser()
    args = parser.parse_args(["--input-folder", "samples", "--output-file", "output/report.xlsx"])

    assert args.input_folder == "samples"
    assert args.output_file == "output/report.xlsx"


def test_cli_parser_accepts_single_dash_aliases():
    from src.gui import normalize_cli_args

    parser = build_arg_parser()
    args = parser.parse_args(normalize_cli_args(["-input-folder", "samples", "-output-file", "output/report.xlsx"]))

    assert args.input_folder == "samples"
    assert args.output_file == "output/report.xlsx"


def test_normalize_cli_args_rewrites_single_dash_long_options():
    from src.gui import normalize_cli_args

    args = normalize_cli_args(["-input-folder", "samples", "-output-file", "output/report.xlsx", "--headless"])

    assert args == ["--input-folder", "samples", "--output-file", "output/report.xlsx", "--headless"]


def test_main_uses_cli_args_when_no_argv_is_passed(monkeypatch, capsys):
    from src.gui import main

    monkeypatch.setattr("src.gui.process_pdf_folder", lambda *args, **kwargs: 2)

    exit_code = main(["-input-folder", "samples", "-output-file", "output/report.xlsx", "--headless"])

    assert exit_code == 0
    captured = capsys.readouterr()
    assert "Workbook: output/report.xlsx" in captured.out


def test_direct_script_entrypoint_runs_help_without_module_error():
    import os
    import subprocess
    import sys

    repo_root = os.path.dirname(os.path.dirname(__file__))
    result = subprocess.run(
        [sys.executable, "src/main.py", "--help"],
        cwd=repo_root,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "Convert CPR PDFs to Excel" in result.stdout
