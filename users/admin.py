from django.contrib import admin
from .models import Profile, VoterRegistration, Voter, Vote


# ── Profile ──────────────────────────────────────────────────────────────────
admin.site.register(Profile)


# ── Voter ─────────────────────────────────────────────────────────────────────
@admin.register(Voter)
class VoterAdmin(admin.ModelAdmin):
    list_display  = ('votername', 'email', 'age', 'gender', 'state', 'city', 'has_voted', 'voterid')
    list_filter   = ('has_voted', 'gender', 'state')
    search_fields = ('votername', 'email', 'voterid')
    ordering      = ('votername',)
    readonly_fields = ('voterid',)


# ── VoterRegistration ─────────────────────────────────────────────────────────
@admin.register(VoterRegistration)
class VoterRegistrationAdmin(admin.ModelAdmin):
    list_display  = ('get_votername', 'get_email', 'get_state', 'get_city')
    search_fields = ('voter__votername', 'voter__email')

    def get_votername(self, obj):
        return obj.voter.votername
    get_votername.short_description = 'Voter Name'
    get_votername.admin_order_field = 'voter__votername'

    def get_email(self, obj):
        return obj.voter.email
    get_email.short_description = 'Email'

    def get_state(self, obj):
        return obj.voter.state
    get_state.short_description = 'State'

    def get_city(self, obj):
        return obj.voter.city
    get_city.short_description = 'City'


# ── Vote (WHO cast WHICH vote) ────────────────────────────────────────────────
@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display  = ('get_voter_name', 'get_voter_email', 'party', 'voted_at')
    list_filter   = ('party',)
    search_fields = ('user__username', 'user__email', 'party')
    ordering      = ('-created_at',)
    readonly_fields = ('user', 'party', 'created_at')

    def get_voter_name(self, obj):
        return obj.user.username
    get_voter_name.short_description = 'Voter (Username)'
    get_voter_name.admin_order_field = 'user__username'

    def get_voter_email(self, obj):
        return obj.user.email
    get_voter_email.short_description = 'Email'
    get_voter_email.admin_order_field = 'user__email'

    def voted_at(self, obj):
        return obj.created_at.strftime('%d %b %Y  %H:%M')
    voted_at.short_description = 'Voted At'
    voted_at.admin_order_field = 'created_at'

    # Make the entire list read-only — votes must never be edited
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


# ── Admin site branding ───────────────────────────────────────────────────────
admin.site.site_header  = 'Election Admin Panel'
admin.site.site_title   = 'Election Admin'
admin.site.index_title  = 'Welcome to the Election Administration Portal'
