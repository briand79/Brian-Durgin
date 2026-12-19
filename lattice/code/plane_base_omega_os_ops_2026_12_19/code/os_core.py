from dataclasses import dataclass, field
from laws_galactus import evaluate

@dataclass
class Service:
    name: str
    priority: int
    capabilities: frozenset
    cpu_quota: int
    memory_quota_mb: int
    state: str = "stopped"
    restarts: int = 0
    cpu_used: int = 0
    memory_used_mb: int = 0

@dataclass
class Supervisor:
    services: dict = field(default_factory=dict)
    config_version: int = 0
    config: dict = field(default_factory=dict)
    clock_offset_ms: int = 0
    def register(self, service):
        if service.name in self.services:
            raise ValueError("duplicate service")
        if not 1 <= service.priority <= 255:
            raise ValueError("priority must be an Act band value 1 to 255")
        if service.cpu_quota <= 0 or service.memory_quota_mb <= 0:
            raise ValueError("quotas must be positive")
        self.services[service.name] = service
        return service.name
    def start_order(self):
        return [item.name for item in sorted(self.services.values(), key=lambda item: item.priority)]
    def start_all(self):
        started = []
        for name in self.start_order():
            self.services[name].state = "running"
            started.append(name)
        return started
    def stop_all(self):
        stopped = []
        for name in reversed(self.start_order()):
            self.services[name].state = "stopped"
            stopped.append(name)
        return stopped
    def crash(self, name, max_restarts=3):
        service = self.services[name]
        service.restarts += 1
        if service.restarts > max_restarts:
            service.state = "failed_closed"
            return service.state
        service.state = "running"
        return "restarted"
    def use_resources(self, name, cpu, memory_mb):
        service = self.services[name]
        if cpu < 0 or memory_mb < 0:
            raise ValueError("resource use cannot be negative")
        if service.cpu_used + cpu > service.cpu_quota:
            return "cpu_quota_exceeded"
        if service.memory_used_mb + memory_mb > service.memory_quota_mb:
            return "memory_quota_exceeded"
        service.cpu_used += cpu
        service.memory_used_mb += memory_mb
        return "ok"
    def apply_config(self, version, config, quorum_votes):
        if version <= self.config_version:
            return "held_not_newer"
        if quorum_votes < 7:
            return "held_quorum"
        self.config_version = version
        self.config = dict(config)
        return "applied"
    def sync_clock(self, offset_ms, source_authenticated):
        if not source_authenticated:
            return "held_unauthenticated_time"
        if abs(offset_ms) > 5000:
            return "held_offset_too_large_step_requires_operator"
        self.clock_offset_ms = offset_ms
        return "synced"

@dataclass
class MessageBus:
    delivered: list = field(default_factory=list)
    def send(self, supervisor, sender, receiver, capability, effects, payload):
        if sender not in supervisor.services or receiver not in supervisor.services:
            return "held_unknown_service"
        if capability not in supervisor.services[sender].capabilities:
            return "held_missing_capability"
        if supervisor.services[receiver].state != "running":
            return "held_receiver_not_running"
        decision = evaluate(effects)
        if not decision.allowed:
            return "held_by_laws_" + "_".join(str(item) for item in decision.held_by)
        self.delivered.append((sender, receiver, capability, payload))
        return "delivered"
