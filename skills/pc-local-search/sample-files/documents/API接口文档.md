# API接口文档 v1.2

## 基础信息
- 基础URL：`https://api.example.com/v1`
- 认证方式：Bearer Token（JWT）
- 请求格式：JSON
- 字符编码：UTF-8

## 1. 用户登录接口

**POST** `/auth/login`

请求参数：
```json
{
  "username": "string (必填，手机号或邮箱)",
  "password": "string (必填，MD5加密后的密码)",
  "captcha": "string (可选，连续失败3次后必填)"
}
```

成功响应（200）：
```json
{
  "code": 0,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "dGhpcyBpcyBhIHJlZnJl...",
    "expires_in": 7200
  }
}
```

错误码说明：
- 10001：用户名或密码错误
- 10002：账号已被锁定（连续失败5次）
- 10003：验证码错误

## 2. 获取用户信息

**GET** `/user/profile`

请求头：`Authorization: Bearer {access_token}`

成功响应（200）：
```json
{
  "code": 0,
  "data": {
    "user_id": 10086,
    "nickname": "张三",
    "avatar": "https://cdn.example.com/avatar/10086.jpg",
    "department": "技术部",
    "role": "developer"
  }
}
```

## 3. 通用错误码
- 40001：Token已过期，请刷新
- 40003：无权限访问该资源
- 50000：服务器内部错误，请联系管理员
