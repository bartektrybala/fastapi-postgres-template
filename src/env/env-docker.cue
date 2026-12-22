package env

import (
	consts "your.module/cue/config:consts"
)

"""
POSTGRES_USER=\(consts.POSTGRES_USER)
POSTGRES_DB=\(consts.POSTGRES_LOCAL_DB)
POSTGRES_PORT=\(consts.POSTGRES_PORT)
POSTGRES_HOST=\(consts.POSTGRES_DB_SERVICE_NAME)
POSTGRES_PASSWORD=\(consts.POSTGRES_PASSWORD)
JWT_SECRET_KEY=\(consts.JWT_SECRET_KEY)
ALLOWED_ORIGINS='["localhost"]'
"""
