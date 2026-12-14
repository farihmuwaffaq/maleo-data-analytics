/**
 * Configuration constants and Script Property keys.
 * Credentials are read from Script Properties at runtime — never stored here.
 */

const CONFIG = {
  TIMEZONE: "Asia/Jakarta",
  TRIGGER_FUNCTION: "daily_update_all_social",
  TRIGGER_HOUR: 9,
  TRIGGER_MINUTE: 30,
  LOCK_TIMEOUT_MS: 30000,
  PROPERTY_KEYS: {
    HOST: "CH_HOST",
    DB: "CH_DB",
    USER: "CH_USER",
    PASS: "CH_PASS",
    PORT: "CH_HTTP_PORT"
  },
  DEFAULT_PORT: "8443"
};
