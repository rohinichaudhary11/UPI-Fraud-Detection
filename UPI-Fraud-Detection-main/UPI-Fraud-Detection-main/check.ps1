param(
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"

python manage.py check
if (-not $SkipTests) {
    python manage.py test
}
