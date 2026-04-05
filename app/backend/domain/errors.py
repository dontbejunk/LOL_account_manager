class PlayerDataError(Exception):
    pass


class InvalidPlayerInputError(PlayerDataError):
    pass


class DuplicatePlayerError(PlayerDataError):
    pass


class PlayerNotFoundError(PlayerDataError):
    pass


class InvalidPlayerDataError(PlayerDataError):
    pass
