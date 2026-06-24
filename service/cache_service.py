import redis


class CacheService:

    def __init__(self):

        self.redis = redis.Redis(
            host="localhost",
            port=6379,
            decode_responses=True
        )

        if not self.redis.exists(
            "knowledge_version"
        ):
            self.redis.set(
                "knowledge_version",
                1
            )

    def get_version(self):

        return self.redis.get(
            "knowledge_version"
        )

    def increment_version(self):

        self.redis.incr(
            "knowledge_version"
        )

    def build_cache_key(
        self,
        question: str
    ):

        version = self.get_version()

        return (
            f"v{version}:{question.lower().strip()}"
        )

    def get(
        self,
        question: str
    ):

        key = self.build_cache_key(
            question
        )

        return self.redis.get(
            key
        )

    def set(
        self,
        question: str,
        answer: str
    ):

        key = self.build_cache_key(
            question
        )

        self.redis.set(
            key,
            answer
        )