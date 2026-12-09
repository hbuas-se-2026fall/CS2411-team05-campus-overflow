package com.campusoverflow.bootstrap.demo;

import com.campusoverflow.identity.api.IdentityApi;
import com.campusoverflow.identity.application.AdminUserService;
import com.campusoverflow.identity.application.CourseService;
import com.campusoverflow.identity.application.CreateCourseCommand;
import com.campusoverflow.identity.application.CreateStaffCommand;
import com.campusoverflow.identity.application.RegisterUserCommand;
import com.campusoverflow.identity.application.UserRegistrationService;
import com.campusoverflow.identity.domain.CourseRole;
import com.campusoverflow.qa.application.command.AnswerCommandService;
import com.campusoverflow.qa.application.command.CommentService;
import com.campusoverflow.qa.application.command.PostCommentCommand;
import com.campusoverflow.qa.application.command.PostQuestionCommand;
import com.campusoverflow.qa.application.command.QuestionCommandService;
import com.campusoverflow.qa.application.command.VoteService;
import com.campusoverflow.qa.domain.TargetType;
import com.campusoverflow.reputation.application.BountyService;
import com.campusoverflow.shared.security.Actor;
import com.campusoverflow.shared.security.Role;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/**
 * 演示数据（仅 demo profile 生效）：一门课、6 个账号、20 个问题，覆盖提问→回答→投票→认证→采纳→评论→悬赏全链路。
 * 课堂演示与验收时可直接登录查看效果；所有账号密码均为 {@value #PASSWORD}。
 */
@Component
@Profile("demo")
public class DemoDataSeeder implements ApplicationRunner {

    public static final String PASSWORD = "Campus2026";
    private static final Logger log = LoggerFactory.getLogger(DemoDataSeeder.class);

    private final IdentityApi identity;
    private final UserRegistrationService registration;
    private final AdminUserService admins;
    private final CourseService courses;
    private final QuestionCommandService questions;
    private final AnswerCommandService answers;
    private final VoteService votes;
    private final CommentService comments;
    private final BountyService bounties;

    public DemoDataSeeder(IdentityApi identity, UserRegistrationService registration, AdminUserService admins,
                          CourseService courses, QuestionCommandService questions, AnswerCommandService answers,
                          VoteService votes, CommentService comments, BountyService bounties) {
        this.identity = identity;
        this.registration = registration;
        this.admins = admins;
        this.courses = courses;
        this.questions = questions;
        this.answers = answers;
        this.votes = votes;
        this.comments = comments;
        this.bounties = bounties;
    }

    @Override
    public void run(ApplicationArguments args) {
        if (identity.findByDisplayName("系统管理员").isPresent()) {
            log.info("演示数据已存在，跳过初始化");
            return;
        }
        Actor system = new Actor(0L, "system", Role.ADMIN); // 引导用虚拟主体，仅用于创建第一个管理员

        long adminId = admins.createStaff(system, new CreateStaffCommand("admin01", "系统管理员",
                "admin@campus.edu.cn", PASSWORD, Role.ADMIN, "信息中心"));
        Actor admin = new Actor(adminId, "系统管理员", Role.ADMIN);

        long teacherId = admins.createStaff(admin, new CreateStaffCommand("T2001", "王老师", "wang@campus.edu.cn",
                PASSWORD, Role.TEACHER, "计算机工程学院"));
        long taId = admins.createStaff(admin, new CreateStaffCommand("TA3001", "李助教", "li@campus.edu.cn",
                PASSWORD, Role.TA, "计算机工程学院"));
        Actor teacher = new Actor(teacherId, "王老师", Role.TEACHER);
        Actor ta = new Actor(taId, "李助教", Role.TA);

        long mingId = registration.register(new RegisterUserCommand("2023001", "小明", "ming@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2301"));
        long hongId = registration.register(new RegisterUserCommand("2023002", "小红", "hong@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2301"));
        long gangId = registration.register(new RegisterUserCommand("2023003", "小刚", "gang@campus.edu.cn",
                PASSWORD, "计算机工程学院", "计科2302"));
        Actor ming = new Actor(mingId, "小明", Role.STUDENT);
        Actor hong = new Actor(hongId, "小红", Role.STUDENT);
        Actor gang = new Actor(gangId, "小刚", Role.STUDENT);
        List.of(mingId, hongId, gangId).forEach(id -> admins.verify(admin, id));

        long courseId = courses.create(teacher, new CreateCourseCommand("CS2001", "数据结构", "2026-秋"));
        courses.join(ta, courseId);
        courses.assignRole(teacher, courseId, taId, CourseRole.TA);
        List.of(ming, hong, gang).forEach(s -> courses.join(s, courseId));

        long q1 = questions.post(ming, new PostQuestionCommand(courseId, "红黑树插入新节点后为什么必须旋转？",
                """
                课上讲到红黑树插入后要做变色和旋转，我理解变色是为了维持“红节点不能相邻”，
                但是为什么某些情况下仅靠变色不够、一定要旋转？有没有一个直观的解释方式？

                ```java
                void insertFixup(Node z) { /* ... */ }
                ```
                """, List.of("数据结构", "红黑树")));

        long a1 = answers.submit(hong, q1, """
                关键在于**黑高**这个不变量：变色只能在局部交换红黑属性，不能改变某条路径上的黑节点个数分布；
                当“父节点与叔节点”颜色不同（叔节点为黑）时，单纯变色会破坏黑高平衡，只能通过旋转把子树结构改成
                可以合法变色的形态。可以这样记：**叔红变色、叔黑旋转**。
                """);
        answers.submit(teacher, q1, """
                补充一个动手的办法：用 5、3、7、1、2 这个序列手工插入一遍，
                在每一步画出树并标注黑高，你会看到第 5 个元素插入时不旋转必然出现两个相邻红节点。
                """);

        votes.cast(gang, TargetType.ANSWER, a1, 1);
        votes.cast(ming, TargetType.ANSWER, a1, 1);
        votes.cast(gang, TargetType.QUESTION, q1, 1);
        answers.endorse(teacher, a1);
        answers.accept(ming, q1, a1);
        comments.post(gang, new PostCommentCommand(TargetType.ANSWER, a1, null, "@小红 “叔红变色、叔黑旋转”这个口诀太好记了，谢谢！"));

        long q2 = questions.post(gang, new PostQuestionCommand(courseId,
                "Spring Boot 中 @Transactional 为什么在同类方法调用时会失效？",
                """
                我在 Service 里写了 `public void a() { b(); }`，其中 `b()` 上标了 `@Transactional`，
                但是抛异常后数据并没有回滚。换成从另一个 Bean 调用 `b()` 就正常了，这是为什么？
                """, List.of("java", "spring-boot", "事务")));
        bounties.open(teacher, q2, 50, 7);

        questions.post(hong, new PostQuestionCommand(courseId, "MySQL 的 ngram 全文索引是如何支持中文检索的？",
                """
                默认的全文索引按空格分词，对中文几乎无效。课程项目里用到了 `WITH PARSER ngram`，
                想知道它的分词粒度 `ngram_token_size` 如何影响检索效果和索引体积？
                """, List.of("mysql", "全文检索")));

        // ---- 以下为补充的演示问题，保证演示库不少于 20 个问题 ----
        questions.post(gang, new PostQuestionCommand(courseId, "B+ 树和 B 树的区别到底体现在哪里？",
                """
                书上说 B+ 树的非叶子节点只存索引、数据都在叶子节点，还把所有叶子串成链表。
                这两点分别带来什么好处？为什么 MySQL 的 InnoDB 选 B+ 树而不是 B 树？
                """, List.of("数据结构", "mysql")));

        questions.post(ming, new PostQuestionCommand(courseId, "快速排序在最坏情况下为什么会退化成 O(n²)？",
                """
                快排平均是 O(n log n)，但书上说最坏是 O(n²)。什么时候会出现这种情况？
                工程上怎么避免，比如三数取中或者随机化枢轴？
                """, List.of("算法", "数据结构")));

        questions.post(hong, new PostQuestionCommand(courseId, "Java 的 HashMap 为什么容量必须是 2 的幂？",
                """
                源码里 `(n - 1) & hash` 这段取下标我理解不了，为什么位运算能替代取模？
                扩容时元素要么原位、要么移动 oldCap，这个结论是怎么推出来的？
                """, List.of("java", "数据结构")));

        questions.post(gang, new PostQuestionCommand(courseId, "Spring 的循环依赖是怎么被三级缓存解决的？",
                """
                A 依赖 B、B 又依赖 A，容器启动却没报错。三级缓存分别是哪三级，各自存什么？
                为什么构造器注入的循环依赖就解决不了，而 setter 注入可以？
                """, List.of("java", "spring-boot")));

        questions.post(ming, new PostQuestionCommand(courseId, "JPA 的 N+1 查询问题该怎么定位和解决？",
                """
                列表页加载 20 条问题，控制台却打了 20 多条 SQL。这是不是 N+1？
                用 `@EntityGraph` 和 `join fetch` 有什么区别，分页场景下哪个更稳？
                """, List.of("java", "spring-boot", "mysql")));

        questions.post(hong, new PostQuestionCommand(courseId, "数据库事务的隔离级别和幻读是什么关系？",
                """
                RR 级别下 MySQL 靠 MVCC 解决了不可重复读，但幻读是不是还要靠间隙锁？
                为什么说 InnoDB 的 RR 已经能在大部分场景下避免幻读？
                """, List.of("mysql", "事务")));

        questions.post(gang, new PostQuestionCommand(courseId, "Redis 缓存和数据库怎么保证一致性？",
                """
                先更新数据库再删缓存，还是先删缓存再更新数据库？两种顺序分别会出什么问题？
                延迟双删到底解决的是哪一段时间窗口的不一致？
                """, List.of("redis", "事务")));

        questions.post(ming, new PostQuestionCommand(courseId, "Git rebase 和 merge 在团队协作里该怎么选？",
                """
                课程要求用 GitHub Flow，功能分支合并进 develop。rebase 能让历史变成一条直线，
                但会不会改写别人的提交？团队里什么情况下该 rebase、什么情况下必须 merge？
                """, List.of("git")));

        questions.post(hong, new PostQuestionCommand(courseId, "单元测试里怎么优雅地 mock 掉时间？",
                """
                业务代码里直接调 `LocalDateTime.now()`，测试断言时间就很难写。
                注入 `Clock` 和用 Mockito mock 静态方法，哪种更推荐？为什么？
                """, List.of("测试", "java")));

        questions.post(gang, new PostQuestionCommand(courseId, "Spring Boot 集成测试为什么要用 Testcontainers？",
                """
                H2 内存库跑集成测试很快，但和真实 MySQL 行为不一致，比如全文索引和锁。
                Testcontainers 每次拉起容器是不是太慢？CI 上怎么优化启动时间？
                """, List.of("测试", "spring-boot", "mysql")));

        questions.post(ming, new PostQuestionCommand(courseId, "TCP 三次握手为什么不能是两次？",
                """
                客户端发 SYN、服务端回 SYN+ACK、客户端再回 ACK。少一次会怎样？
                为什么说两次握手无法防止历史重复连接请求造成的资源浪费？
                """, List.of("网络")));

        questions.post(hong, new PostQuestionCommand(courseId, "HTTP 缓存里强缓存和协商缓存的优先级是怎样的？",
                """
                `Cache-Control: max-age` 和 `ETag` / `If-None-Match` 同时存在时，浏览器先看哪个？
                304 响应算不算命中缓存，会不会影响页面首屏时间？
                """, List.of("网络", "前端")));

        questions.post(gang, new PostQuestionCommand(courseId, "React 里 useEffect 的依赖数组到底该怎么写？",
                """
                少了依赖会拿到旧值，多了依赖又会无限请求。
                什么情况下应该把函数提到组件外，什么情况下该用 useCallback？
                """, List.of("前端")));

        questions.post(ming, new PostQuestionCommand(courseId, "前端怎么做 XSS 防护才算到位？",
                """
                用户提交的内容要渲染成 Markdown，直接 `dangerouslySetInnerHTML` 会不会被注入脚本？
                后端过滤和前端转义，哪一层才是真正的防线？
                """, List.of("前端", "安全")));

        questions.post(hong, new PostQuestionCommand(courseId, "DDD 里的聚合根边界应该怎么划？",
                """
                问题和回答算不算同一个聚合？如果回答单独成聚合，采纳时怎么保证一致性？
                聚合之间只能通过 ID 引用，这条规则的目的是什么？
                """, List.of("架构", "ddd")));

        questions.post(gang, new PostQuestionCommand(courseId, "事务性发件箱模式解决了什么分布式一致性问题？",
                """
                业务表和 outbox 表在同一个本地事务里写入，再由中继异步投递。
                这样做的代价是什么？消费端为什么必须做幂等？
                """, List.of("架构", "事务")));

        questions.post(ming, new PostQuestionCommand(courseId, "怎么给一个 Spring Boot 接口做性能压测？",
                """
                想验证问题列表接口的 P95 在 500ms 以内，用什么工具比较合适？
                JMeter 和 wrk 的区别在哪，压测时数据库和连接池要怎么调？
                """, List.of("测试", "spring-boot")));

        log.info("演示数据初始化完成：管理员 admin01 / 教师 T2001 / 助教 TA3001 / 学生 2023001-2023003，密码 {}", PASSWORD);
    }
}
