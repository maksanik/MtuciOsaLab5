listen {
  address = "127.0.0.1"
  port = 4040
}
namespace "nginxlog" {
  source {
    files = ["/var/log/nginx/access.log"]
  }
  format = "$remote_addr - $remote_user [$time_local] \"$request\" $status $body_bytes_sent \"$http_referer\" \"$http_user_agent\""
}
