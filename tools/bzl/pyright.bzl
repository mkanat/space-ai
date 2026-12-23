"""Basedpyright type-checking test macro."""

load("@rules_py//py:defs.bzl", "PyInfo", _py_test = "py_test")
load("@rules_python//python:py_info.bzl", LegacyPyInfo = "PyInfo")

_NativeExtensionsInfo = provider(
    "Collects native extensions from dependencies.",
    fields = {"transitive_native_extensions": "depset of native extension files"},
)

def _native_extensions_collector_aspect_impl(target, ctx):
    transitive_native_extensions = []
    native_extensions = []
    if LegacyPyInfo in target and DefaultInfo in target:
        for file in target[DefaultInfo].files.to_list():
            if file.extension in ["so", "pyd"]:
                native_extensions.append(file)
    transitive_native_extensions.append(depset(native_extensions))
    for dep in getattr(ctx.rule.attr, "deps", []):
        if _NativeExtensionsInfo in dep:
            transitive_native_extensions.append(dep[_NativeExtensionsInfo].transitive_native_extensions)

    for venv in getattr(ctx.rule.attr, "venv", []):
        if _NativeExtensionsInfo in venv:
            transitive_native_extensions.append(venv[_NativeExtensionsInfo].transitive_native_extensions)
    return [_NativeExtensionsInfo(
        transitive_native_extensions = depset(transitive = transitive_native_extensions),
    )]

_native_extensions_collector_aspect = aspect(
    implementation = _native_extensions_collector_aspect_impl,
    attr_aspects = ["deps", "venv"],
)

def _pyright_sources_impl(ctx):
    packages = {ctx.label.package: None}
    for dep in ctx.attr.deps:
        if dep.label.package.startswith(ctx.label.package + "/"):
            packages[dep.label.package] = None
    files = depset(
        ctx.files.srcs,
        transitive = [dep[PyInfo].transitive_sources for dep in ctx.attr.deps] +
                     [dep[PyInfo].transitive_pyi_files for dep in ctx.attr.deps],
    )
    paths = []
    for file in files.to_list():
        if file.owner.package in packages and file.extension in ["py", "pyi"]:
            paths.append(file.short_path)
    sources_file = ctx.actions.declare_file(ctx.label.name + ".txt")
    ctx.actions.write(sources_file, "".join([path + "\n" for path in sorted(paths)]))
    return [DefaultInfo(files = depset([sources_file]))]

_pyright_sources = rule(
    implementation = _pyright_sources_impl,
    attrs = {
        "deps": attr.label_list(providers = [PyInfo]),
        "srcs": attr.label_list(allow_files = [".py", ".pyi"]),
    },
)

def _pyright_deps_impl(ctx):
    transitive_sources = depset(
        transitive = [dep[PyInfo].transitive_sources for dep in ctx.attr.deps],
    )
    transitive_pyi_files = depset(
        transitive = [dep[PyInfo].transitive_pyi_files for dep in ctx.attr.deps],
    )
    imports = depset(
        transitive = [dep[PyInfo].imports for dep in ctx.attr.deps],
    )
    virtual_dependencies = depset(
        transitive = [dep[PyInfo].virtual_dependencies for dep in ctx.attr.deps],
    )
    virtual_resolutions = depset(
        transitive = [dep[PyInfo].virtual_resolutions for dep in ctx.attr.deps],
    )
    transitive_native_extensions = depset(
        transitive = [
            dep[_NativeExtensionsInfo].transitive_native_extensions
            for dep in ctx.attr.deps
        ],
    )
    source_and_stub_files = depset(transitive = [transitive_sources, transitive_pyi_files])
    placeholder = ctx.actions.declare_file(ctx.label.name + "_native_extension_placeholder")
    ctx.actions.write(placeholder, "")
    placeholders = {}
    for extension in transitive_native_extensions.to_list():
        if extension.short_path.startswith("../"):
            placeholders[extension.short_path.removeprefix("../")] = placeholder
        else:
            placeholders[ctx.workspace_name + "/" + extension.short_path] = placeholder
    return [
        DefaultInfo(
            files = source_and_stub_files,
            runfiles = ctx.runfiles(
                transitive_files = source_and_stub_files,
                root_symlinks = placeholders,
            ),
        ),
        PyInfo(
            transitive_sources = transitive_sources,
            transitive_pyi_files = transitive_pyi_files,
            imports = imports,
            virtual_dependencies = virtual_dependencies,
            virtual_resolutions = virtual_resolutions,
        ),
    ]

_pyright_deps = rule(
    implementation = _pyright_deps_impl,
    attrs = {
        "deps": attr.label_list(
            providers = [PyInfo],
            aspects = [_native_extensions_collector_aspect],
        ),
    },
)

def pyright_test(name, deps = [], srcs = [], **kwargs):
    """Type-check Python sources in this package with basedpyright.

    Args:
        name: Test target name.
        deps: All Python targets in this package (py_library, py_test,
            py_binary). Their sources are type-checked and their
            transitive deps provide import resolution.
        srcs: Additional Python source files not covered by any target.
        **kwargs: Additional py_test attributes (tags, size, etc.).
    """
    _pyright_deps(
        name = name + "_deps",
        testonly = True,
        deps = deps,
    )

    _pyright_sources(
        name = name + "_sources",
        testonly = True,
        deps = deps,
        srcs = srcs,
    )

    env = dict(kwargs.pop("env", {}))
    env["FORCE_COLOR"] = "1"

    tags = ["no-lint", "pyright"] + kwargs.pop("tags", [])
    size = kwargs.pop("size", "small")

    _py_test(
        name = name,
        size = size,
        srcs = ["//tools/bzl:pyright_test_runner.py"] + srcs,
        main = "//tools/bzl:pyright_test_runner.py",
        args = [
            "$(rlocationpath //tools:basedpyright_cli)",
            "$(rlocationpath //:pyproject.toml)",
            "$(rlocationpath :" + name + "_sources)",
        ],
        data = [
            ":" + name + "_sources",
            "//:pyproject.toml",
            "//tools:basedpyright_cli",
        ],
        deps = [
            ":" + name + "_deps",
            "//tools:runfiles",
        ],
        env = env,
        tags = tags,
        **kwargs
    )
