# handlers/client/__init__.py

from .common import router as main_router
from .repair import router as repair_router
from .tracking import router as tracking_router
from .history import router as history_router
from .faq import router as faq_router
from .service import router as service_router

router = main_router
router.include_router(repair_router)
router.include_router(tracking_router)
router.include_router(history_router)
router.include_router(faq_router)
router.include_router(service_router)