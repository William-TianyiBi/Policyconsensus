# Lazy imports to avoid loading CoppeliaSim dependencies at module level
# This allows the module to be imported even if CoppeliaSim is not available
__all__ = ['RlbenchRunner', 'RlbenchParallelRunner', 'RlbenchNonParallelRunner', 'BaseRunner']

def __getattr__(name):
    if name == 'RlbenchRunner' or name == 'RlbenchParallelRunner' or name == 'RlbenchNonParallelRunner':
        from modular_policy.env_runner.rlbench_runner import RlbenchRunner, RlbenchParallelRunner, RlbenchNonParallelRunner
        return globals().get(name)
    elif name == 'BaseRunner':
        from modular_policy.env_runner.base_runner import BaseRunner
        return BaseRunner
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")

