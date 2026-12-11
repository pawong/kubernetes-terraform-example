resource "kubernetes_namespace_v1" "observability" {
  metadata {
    name = var.module_name
  }
}

resource "kubernetes_ingress_v1" "ingress" {
  metadata {
    name      = "${var.module_name}-ingress"
    namespace = kubernetes_namespace_v1.observability.metadata[0].name
  }
  spec {
    rule {
      host = "${var.subdomain}.${var.domain}"
      http {
        path {
          backend {
            service {
              name = "kube-prom-stack-grafana"
              port {
                number = 80
              }
            }
          }
        }
      }
    }
  }
}
