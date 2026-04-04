from anime_data_platform.paths import CONFIGS_DIR, DATA_DIR, PROJECT_ROOT, SQL_DIR


def test_core_project_paths_exist() -> None:
    assert PROJECT_ROOT.exists()
    assert CONFIGS_DIR.exists()
    assert DATA_DIR.exists()
    assert SQL_DIR.exists()
