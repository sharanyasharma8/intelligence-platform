from fastapi import APIRouter

from daurcomm_api.api.routes.activity import router as activity_router
from daurcomm_api.api.routes.auth import router as auth_router
from daurcomm_api.api.routes.campaign_finance import router as campaign_finance_router
from daurcomm_api.api.routes.campaign_metrics import router as campaign_metrics_router
from daurcomm_api.api.routes.campaigns import router as campaigns_router
from daurcomm_api.api.routes.clients import router as clients_router
from daurcomm_api.api.routes.deliverables import router as deliverables_router
from daurcomm_api.api.routes.health import router as health_router
from daurcomm_api.api.routes.my_work import router as my_work_router
from daurcomm_api.api.routes.organization import router as organization_router
from daurcomm_api.api.routes.projects import router as projects_router
from daurcomm_api.api.routes.tasks import router as tasks_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router)
api_router.include_router(activity_router)
api_router.include_router(clients_router)
api_router.include_router(campaigns_router)
api_router.include_router(campaign_finance_router)
api_router.include_router(campaign_metrics_router)
api_router.include_router(deliverables_router)
api_router.include_router(auth_router)
api_router.include_router(organization_router)
api_router.include_router(projects_router)
api_router.include_router(tasks_router)
api_router.include_router(my_work_router)
