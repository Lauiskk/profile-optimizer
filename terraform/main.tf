resource "vercel_project" "platform_web" {
  name      = "profile-optimizer-platform"
  framework = "nextjs"
  
  git_repository = {
    type = "github"
    repo = var.github_repo
  }
  
  root_directory = "web"
  
  environment = [
    {
      key    = "NEXT_PUBLIC_SUPABASE_URL"
      value  = var.supabase_url
      target = ["production", "preview", "development"]
    },
    {
      key    = "NEXT_PUBLIC_SUPABASE_ANON_KEY"
      value  = var.supabase_anon_key
      target = ["production", "preview", "development"]
    }
  ]
}

# Note: Supabase doesn't have an official free-tier friendly Terraform provider
# for managing database schemas directly from scratch easily without enterprise API access,
# so Supabase projects are typically instantiated manually, and we inject their credentials here.
