package env

import (
	consts "your.module/cue/config:consts"
)

"""
POSTGRES_USER=\(consts.POSTGRES_USER)
POSTGRES_DB=\(consts.POSTGRES_TEST_DB)
POSTGRES_PORT=\(consts.POSTGRES_PORT)
POSTGRES_HOST=\(consts.LOCALHOST)
POSTGRES_PASSWORD=\(consts.POSTGRES_PASSWORD)
ALLOWED_ORIGINS='["*"]'
JWT_SECRET_KEY=dummy-secret-secret-secret-secret-secret-secret-secret-value-value-secret-value
"""
