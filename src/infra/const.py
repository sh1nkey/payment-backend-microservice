from enum import StrEnum, unique


@unique
class QueueEnum(StrEnum):
    PROCESS_ORDERS = "payments.new"
    RETRY_5S = "payments.retry.first"
    RETRY_25S = "payments.retry.second"
    RETRY_125S = "payments.retry.last"

    DEAD_LETTER = "payments.dead"



@unique
class MethodEnum(StrEnum):
    GET = 'GET'
    POST = 'POST'
    PATCH = 'PATCH'
    PUT = 'PUT'
    DELETE = 'DELETE'