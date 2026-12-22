import fcm
from db import execute, query_all


def push_to_users(
    user_ids: list[int],
    data: dict,
    title: str = "",
    body: str = "",
    tag: str | None = None,
    data_only: bool = False,
) -> dict:
    summary = {"devices": 0, "sent": 0, "failed": 0}
    if not user_ids:
        return summary

    placeholders = ", ".join(["%s"] * len(user_ids))
    devices = query_all(
        f"SELECT id, fcm_token FROM devices WHERE user_id IN ({placeholders})",
        user_ids,
    )
    summary["devices"] = len(devices)

    for dev in devices:
        if data_only:
            message = fcm.build_data_message(dev["fcm_token"], data)
        else:
            message = fcm.build_message(
                "token",
                dev["fcm_token"],
                title,
                body,
                data=data,
                tag=tag,
            )

        try:
            status, resp = fcm.send(message)
        except Exception as e:
            print(f"[PUSH] Gagal mengirim ke device {dev['id']}: {e}")
            summary["failed"] += 1
            continue

        if status == 200:
            summary["sent"] += 1
        else:
            summary["failed"] += 1
            if fcm.is_token_dead(status, resp):
                execute("DELETE FROM devices WHERE id = %s", (dev["id"],))

    return summary