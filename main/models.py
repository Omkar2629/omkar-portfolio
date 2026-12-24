from django.db import models
from django.utils.text import slugify
from django.contrib.auth.models import User

class Skill(models.Model):
    published = models.BooleanField(default=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="skills", null=True, blank=True
    )

    category = models.CharField(max_length=100)  # ⭐ Soft Skills / Tools
    name = models.CharField(max_length=100)      # ⭐ actual skill
    proficiency = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return f"{self.category} - {self.name}"

class Project(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    tech_stack = models.CharField(max_length=200)
    github_link = models.URLField(blank=True)
    live_link = models.URLField(blank=True)
    summary = models.CharField(max_length=245, blank=True, help_text="Short introduction for the project card.")
    cover = models.ImageField(upload_to='projects/', blank=True)
    published = models.BooleanField(default=True, help_text="Uncheck to save as a draft.")
    position = models.PositiveIntegerField(default=0, help_text="Lower numbers appear first.")
    created_date = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:42] or 'project'
            self.slug = base
            counter = 1
            while Project.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                counter += 1
                self.slug = f'{base}-{counter}'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class Internship(models.Model):
    published = models.BooleanField(default=True)
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    duration = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.company


class Education(models.Model):
    published = models.BooleanField(default=True)
    degree = models.CharField(max_length=200)
    institute = models.CharField(max_length=200)
    score = models.CharField(max_length=50, blank=True, editable=False)
    year = models.CharField(max_length=50)

    def __str__(self):
        return self.degree

class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    message = models.TextField()
    opened = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Certification(models.Model):
    title = models.CharField(max_length=250)
    issuer = models.CharField(max_length=200)
    year = models.CharField(max_length=10)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='certifications/', null=True, blank=True)
    published = models.BooleanField(default=True)
    credential_link = models.URLField(blank=True)

    def __str__(self):
        return self.title


class Profile(models.Model):
    designation = models.CharField(max_length=110, default="Robotics Operations Center Intern at ATI Motors")
    bio = models.TextField(max_length=500, default="I work in robotics operations and data analytics, and build backend applications with Python and Django.")
    location = models.CharField(max_length=90, default="Bengaluru, India")
    portrait = models.ImageField(upload_to="profile/", blank=True)
    resume = models.FileField(upload_to="resumes/", blank=True)
    email = models.EmailField(default="omkarsubhankar263@gmail.com")
    github = models.URLField(default="https://github.com/Omkar2629")
    linkedin = models.URLField(default="https://www.linkedin.com/in/omkarsubhankar/")

    def __str__(self):
        return "Portfolio profile"
