"""Project py_test macro using pytest."""

load("@rules_py//py:defs.bzl", "py_pytest_test")

_DEFAULT_TEST_ENV = {
    "OMP_WAIT_POLICY": "PASSIVE",
    "GOMP_SPINCOUNT": "0",
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
}

def py_test(name, **kwargs):
    """Wraps rules_py's pytest test driver.

    Args:
      name: Name of the test target.
      **kwargs: Additional arguments passed through to rules_py's
        `py_pytest_test`.
    """
    deps = list(kwargs.pop("deps", []))
    if "@pypi//pytest" not in deps:
        deps = deps + ["@pypi//pytest"]

    # py_pytest_test eagerly converts deps to a list, so its deps cannot
    # contain a select(). This alias resolves to @pypi//coverage under
    # `bazel coverage` and to @pypi//pytest otherwise.
    deps = deps + [
        "//tools/bzl:coverage_pytest_dependency",
    ]

    data = list(kwargs.pop("data", [])) + [
        "//:pyproject.toml",
    ]

    env = dict(_DEFAULT_TEST_ENV)
    env.update(kwargs.pop("env", {}))

    py_pytest_test(
        name = name,
        data = data,
        deps = deps,
        env = env,
        **kwargs
    )
