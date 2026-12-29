USE kampus_notif;

CREATE TABLE IF NOT EXISTS runs (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT          NOT NULL,
    client_id    VARCHAR(64)  NOT NULL,
    started_at   DATETIME     NOT NULL,
    finished_at  DATETIME     NOT NULL,
    distance_m   INT          NOT NULL,
    duration_s   INT          NOT NULL,
    avg_pace_s   INT          NULL,
    start_label  VARCHAR(150) NULL,
    splits       JSON         NOT NULL,
    preview      JSON         NOT NULL,
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_runs_client (user_id, client_id),
    KEY idx_runs_user (user_id, started_at),
    CONSTRAINT fk_runs_user FOREIGN KEY (user_id)
        REFERENCES users (id) ON DELETE CASCADE
) ENGINE = InnoDB;

CREATE TABLE IF NOT EXISTS run_points (
    run_id     INT           NOT NULL,
    seq        INT           NOT NULL,
    lat        DECIMAL(9, 6) NOT NULL,
    lng        DECIMAL(9, 6) NOT NULL,
    elapsed_s  INT           NOT NULL,
    PRIMARY KEY (run_id, seq),
    CONSTRAINT fk_run_points_run FOREIGN KEY (run_id)
        REFERENCES runs (id) ON DELETE CASCADE
) ENGINE = InnoDB;
