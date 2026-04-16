from src.usecase.interfaces import OutboxUsecasePublishable


async def test_worker_outbox_send(
    create_payment, outbox_publisher: OutboxUsecasePublishable
) -> None:
    success, failed = await outbox_publisher.publish_from_outbox(1)
    assert success == 1, f"Success: {success} / Failed: {failed}"
    assert failed == 0, f"Success: {success} / Failed: {failed}"

    success, failed = await outbox_publisher.publish_from_outbox(1)
    assert success == 0, f"Success: {success} / Failed: {failed}"
    assert failed == 0, f"Success: {success} / Failed: {failed}"


async def test_worker_outbox_mark_as_failed(
    create_payment, mock_outbox_publisher_failing: OutboxUsecasePublishable
) -> None:
    success, failed = await mock_outbox_publisher_failing.publish_from_outbox(1)
    assert success == 0, f"Success: {success} / Failed: {failed}"
    assert failed == 1, f"Success: {success} / Failed: {failed}"
