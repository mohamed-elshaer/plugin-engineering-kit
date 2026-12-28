[ApiController]
[Route(Routes.Vouchers)]
public class VouchersController : ControllerBase
{
    [HttpGet, Route("unposted-list")]
    public Task<IActionResult> Unposted() => Ok();

    [HttpPost]
    [Route("{id}/post-voucher")]
    public Task<IActionResult> Post(int id) => Ok();

    [HttpPut("{id}")]
    public Task<IActionResult> Edit(int id) => Ok();

    [HttpGet("{id}")]
    public Task<IActionResult> Get(int id) => Ok();
}
