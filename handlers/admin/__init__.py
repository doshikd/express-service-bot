# handlers/admin/__init__.py
from .common import router as main_router
from .orders_list_search import router as order_list_search_router
from .management import router as management_router
from .mode_switcher import router as mode_switcher_router
from .stats import router as stats_router

router = main_router
router.include_router(order_list_search_router)
router.include_router(management_router)
router.include_router(mode_switcher_router)
router.include_router(stats_router)