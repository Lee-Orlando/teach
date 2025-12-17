from django import forms
from django.contrib.auth.models import User

class CustomUserCreationForm(forms.ModelForm):
    # 直接使用ModelForm而不是UserCreationForm，避免内置的密码验证
    password1 = forms.CharField(
        label="密码",
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text="请设置密码。",
        required=True,
    )
    password2 = forms.CharField(
        label="确认密码",
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        strip=False,
        help_text="请再次输入密码进行确认。",
        required=True,
    )
    
    class Meta:
        model = User
        fields = ('username',)
        labels = {
            'username': '用户名',
        }
    
    def clean_password2(self):
        # 只检查密码是否匹配，不做其他验证
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('两次输入的密码不匹配')
        return password2
    
    def save(self, commit=True):
        # 创建用户并设置密码，不进行额外验证
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])  # set_password会处理密码哈希
        if commit:
            user.save()
        return user