


class Statistics:
    def __init__(self):
        self.completed = False
        self.total_actions = 0
        self.total_bumps = 0
        self.total_failed_interactions = 0

    def __repr__(self):
        return (
            f"""completed: {self.completed} """ +
            f"""total_actions: {self.total_actions} """ +
            f"""total_bumps: {self.total_bumps} """ +
            f"""total_failed_interactions: {self.total_failed_interactions} """
        )


def EQ(target, source):
    return target == source

def LE(target, source):
    return target <= source

def GE(target, source):
    return target >= source

def LT(target, source):
    return target < source

def GT(target, source):
    return target > source

def NE(target, source):
    return target != source

class StarRule:
    def __init__(self,
                 level_completed=None,
                 max_actions=None,
                 max_bumps=None,
                 max_failed_interactions=None,
                 label=None):

        self.completed = level_completed
        self.max_actions = max_actions
        self.max_bumps = max_bumps
        self.max_failed_interactions = max_failed_interactions
        self.label = label

    @staticmethod
    def _check(source, operator: callable, target):
        if target is None:
            return True
        return operator(source, target)

    def is_earned(self, stats:Statistics):
        """Check if the star rule is earned based on the provided statistics."""
        if not self._check(stats.completed, EQ, self.completed):
            return False
        if not self._check(stats.total_actions, LE, self.max_actions):
            return False
        if not self._check(stats.total_bumps, LE, self.max_bumps):
            return False
        if not self._check(stats.total_failed_interactions, LE, self.max_failed_interactions):
            return False
        return True

    def __repr__(self):
        return (
            (f"""completed: {self.completed} """ if self.completed is not None else "") +
            (f"""max_actions: {self.max_actions} """ if self.max_actions is not None else "") +
            (f"""max_bumps: {self.max_bumps} """ if self.max_bumps is not None else "") +
            (f"""max_failed_interactions: {self.max_failed_interactions} """ if self.max_failed_interactions is not None else "")
        )

    def to_json(self):
        data = {}
        if self.completed is not None:
            data["completed"] = self.completed
        if self.max_actions is not None:
            data["max_actions"] = self.max_actions
        if self.max_bumps is not None:
            data["max_bumps"] = self.max_bumps
        if self.max_failed_interactions is not None:
            data["max_failed_interactions"] = self.max_failed_interactions
        if self.label is not None:
            data["label"] = self.label
        return data

    @staticmethod
    def from_json(json_object):
        instance = StarRule()
        if "completed" in json_object:
            instance.completed = json_object["completed"]
        if "max_actions" in json_object:
            instance.max_actions = json_object["max_actions"]
        if "max_bumps" in json_object:
            instance.max_bumps = json_object["max_bumps"]
        if "max_failed_interactions" in json_object:
            instance.max_failed_interactions = json_object["max_failed_interactions"]
        if "label" in json_object:
            instance.label = json_object["label"]
        return instance

