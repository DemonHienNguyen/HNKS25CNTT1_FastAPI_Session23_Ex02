from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from typing import Any
app = FastAPI()


ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "https://frontend.example.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

TOKENS = {
    "admin-token": {
        "username": "admin01",
        "role": "admin",
        "is_active": True,
    },
    "user-token": {
        "username": "student01",
        "role": "user",
        "is_active": True,
    },
    "locked-token": {
        "username": "locked01",
        "role": "user",
        "is_active": False,
    },
}


@app.middleware("http")
async def authentication_middleware(request, call_next):
    response = await call_next(request)
    response.headers["X-System-Name"] = "Learning Management System"
    return response



def get_current_user(token: str = Depends(oauth2_scheme)):
    user = TOKENS.get(token)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )
    if not user["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="User account is inactive",
        )
    return user


def require_admin(current_user: dict = Depends(get_current_user)):
    # Sai logic: user đang hoạt động cũng được đi tiếp.
    if current_user["role"] == "admin":
        return current_user

    raise HTTPException(
        status_code=403,
        detail="Admin permission required",
    )


@app.get("/health")
def health_check():
    return {"status": "UP"}


@app.get("/courses")
def get_courses(current_user: dict= Depends(get_current_user)):
    return {
        "items": [
            {"id": 1, "name": "FastAPI Basic"},
            {"id": 2, "name": "FastAPI Security"},
        ]
    }


@app.delete("/admin/courses/{course_id}")
def delete_course(
    course_id: int,
    current_user: dict = Depends(require_admin),
):
    return {
        "message": f"Course {course_id} has been deleted",
        "deleted_by": current_user["username"],
    }
    
    
# Lỗi phân quyền trong Require_admin

#  khi xét quyền admin ta thấy:

# if current_user["role"] == "admin" or current_user["is_active"]:
# Tức khi chỉ cần đạt 1 trong 2 điều kiện là sẽ được phép kể cả người dùng không có quyền


# Lỗi Middleware yêu cầu Authorization với mọi request

# Do đoạn middleware này chạy trước endpoint
# Nó sẽ không biết /health là enpoint public hay /course là enpoint 
# cần phải đăng nhập nên nó sẽ luôn trả về 401 Unauthorized
# Trong khi /health phải trả về 200 OK

# Lỗi Middleware chặn OPTIONS 
# Browser thường gửi CORS prefight

# Request này không phải nhất thiết chứa jwt
# nhưng Middleware lại kiểm tra if "authorization" not in request.headers:
# => Không có Authorization => 401


#Lỗi CORS chop phép mọi Origin 
# allow_origins=["*"] 
#  Có nghĩa là tất cả loại nào như
# http://localhost:5173      → cho phép
# https://frontend.example   → cho phép
# https://unknown-website.com → cũng cho phép
# https://evil.example       → cũng cho phép

# Trong khi chỉ cho phép 2 fontend được quy định
# Ngoài ra còn có:
# allow_credentials=True
# Việc dùng allow_origins=["*"] là cấu hình không phù  hợp cho trường hợp allow_credentials

