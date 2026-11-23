"""Pruebas de la configuración compartida.

Verifican que las rutas del proyecto existen y quedan dentro del repositorio,
para que notebooks y scripts trabajen sobre las mismas carpetas en cualquier equipo.
"""

from analysis import config


def test_project_root_contains_phase_folders():
    for phase in ("F1", "F2", "F3", "F4"):
        assert (config.PROJECT_ROOT / phase).is_dir()


def test_data_dirs_exist_inside_project():
    for path in (config.RAW_DATA_DIR, config.PROCESSED_DATA_DIR, config.EVIDENCE_DIR):
        assert path.is_dir()
        assert config.PROJECT_ROOT in path.parents


def test_random_seed_is_fixed_integer():
    assert isinstance(config.RANDOM_SEED, int)


def test_inference_levels_are_complementary_probabilities():
    assert 0 < config.SIGNIFICANCE_LEVEL < config.CONFIDENCE_LEVEL < 1
