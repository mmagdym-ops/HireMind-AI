def test_package_version() -> None:
    from resume_screening_ml import __version__

    assert __version__ == "0.1.0"
