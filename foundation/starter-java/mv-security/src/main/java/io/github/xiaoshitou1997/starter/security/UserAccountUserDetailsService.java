package io.github.xiaoshitou1997.starter.security;

import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

@Service
public class UserAccountUserDetailsService implements UserDetailsService {

    private final UserRepository userRepository;

    public UserAccountUserDetailsService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    @Override
    public UserDetails loadUserByUsername(String username) {
        UserEntity user = userRepository.findByUsername(username)
            .orElseThrow(() -> new UsernameNotFoundException(username));
        if (user.getStatus() != UserStatusEnum.ACTIVE) {
            throw new org.springframework.security.authentication.DisabledException(username);
        }
        return User.withUsername(user.getUsername())
            .password(user.getPasswordHash())
            .roles("USER")
            .build();
    }
}
