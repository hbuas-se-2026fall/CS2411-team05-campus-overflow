package com.campusoverflow.reputation.application;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.campusoverflow.identity.api.IdentityApi;
import com.campusoverflow.qa.api.QaQueryApi;
import com.campusoverflow.qa.api.QuestionRef;
import com.campusoverflow.reputation.api.event.BountyOpenedEvent;
import com.campusoverflow.reputation.domain.Bounty;
import com.campusoverflow.reputation.domain.BountyRepository;
import com.campusoverflow.reputation.domain.ReputationAccount;
import com.campusoverflow.reputation.domain.ReputationAccountRepository;
import com.campusoverflow.shared.audit.AuditTrail;
import com.campusoverflow.shared.event.IntegrationEventPublisher;
import com.campusoverflow.shared.security.Actor;
import com.campusoverflow.shared.security.Role;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

/** 悬赏发起：账户由注册事件异步开户，发起时若尚未落库应就地补齐，而不是返回 404。 */
@ExtendWith(MockitoExtension.class)
class BountyServiceTest {

    @Mock private BountyRepository bounties;
    @Mock private ReputationAccountRepository accounts;
    @Mock private ReputationLedgerService ledgerService;
    @Mock private QaQueryApi qa;
    @Mock private IdentityApi identity;
    @Mock private IntegrationEventPublisher events;
    @Mock private AuditTrail audit;

    private BountyService service;

    private static final long TEACHER_ID = 5L;
    private static final long QUESTION_ID = 21L;
    private static final long COURSE_ID = 1L;
    private static final Actor TEACHER = new Actor(TEACHER_ID, "王老师", Role.TEACHER);

    @BeforeEach
    void setUp() {
        Clock clock = Clock.fixed(Instant.parse("2026-12-09T00:00:00Z"), ZoneOffset.UTC);
        service = new BountyService(bounties, accounts, ledgerService, qa, identity, events, audit, clock);
    }

    @Test
    @DisplayName("账户尚未创建时发起悬赏：按教师初始积分开户并冻结，不抛 404")
    void opensAccountWhenMissingThenFreezes() {
        when(qa.findQuestion(QUESTION_ID)).thenReturn(Optional.of(
                new QuestionRef(QUESTION_ID, 2L, COURSE_ID, "题", null, false)));
        when(identity.canManageCourse(TEACHER_ID, COURSE_ID)).thenReturn(true);
        when(accounts.findByUserId(TEACHER_ID)).thenReturn(Optional.empty());
        when(accounts.save(any(ReputationAccount.class))).thenAnswer(inv -> inv.getArgument(0));
        when(bounties.save(any(Bounty.class))).thenAnswer(inv -> {
            Bounty bounty = inv.getArgument(0);
            bounty.assignId(77L);
            return bounty;
        });

        service.open(TEACHER, QUESTION_ID, 50, 7);

        ArgumentCaptor<ReputationAccount> saved = ArgumentCaptor.forClass(ReputationAccount.class);
        verify(accounts, times(2)).save(saved.capture());
        ReputationAccount frozen = saved.getValue();
        assertThat(frozen.userId()).isEqualTo(TEACHER_ID);
        assertThat(frozen.availablePoints()).isEqualTo(950);
        assertThat(frozen.frozenPoints()).isEqualTo(50);
        verify(events).publish(any(BountyOpenedEvent.class));
    }
}
